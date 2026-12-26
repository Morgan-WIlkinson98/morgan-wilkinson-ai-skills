#!/usr/bin/env python3
# Validates a branch's changelog entries against the strict format in
# skills/changelog/SKILL.md ("Entry format") and renders PR bodies from them.
# Python 3 stdlib only. Exit codes: 0 valid, 1 invalid, 2 usage or git error.
import argparse
import datetime
import re
import subprocess
import sys

UNRELEASED = "changelog/unreleased/"
CUTOFF = "2026-12-26"
TYPES = ("Feature", "Fix", "Change", "Removal", "Security")
SECTIONS = (("What changed", True), ("Why", True), ("Approach", False), ("How to test", True), ("Review focus", False))
SINGLE_PARAGRAPH = ("What changed", "Why")
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
FILE_NAME = re.compile(rf"(\d{{4}}-\d{{2}}-\d{{2}})-(?:(\d+)-)?({SLUG})\.md")
FEATURE_BRANCH = re.compile(rf"feature/(?:(\d+)-)?({SLUG})")
RELEASE_BRANCH = re.compile(r"release/\d{4}-\d{2}-\d{2}(?:-\d+)?")
OWNER_REPO = r"([A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)/([A-Za-z0-9._-]+)"
ISSUE_LINE = re.compile(rf"- \*\*Issue:\*\* (?:none|\[#(\d+)\]\(https://github\.com/{OWNER_REPO}/issues/(\d+)\))")
TYPE_LINE = re.compile(r"- \*\*Type:\*\* (\S+)")
BRANCH_LINE = re.compile(r"- \*\*Branch:\*\* `([^`\s]+)`")
PR_LINE = re.compile(
    rf"- \*\*Pull request:\*\* \[#(<n>|\d+)\]\(https://github\.com/{OWNER_REPO}/pull/(<n>|\d+)\)"
    rf" · \[Files changed\]\(https://github\.com/{OWNER_REPO}/pull/(<n>|\d+)/files\)"
)
REMOTE = re.compile(rf"github\.com[:/]{OWNER_REPO}?$")
FENCE = re.compile(r"(```|~~~)")


class GitError(Exception):
    pass


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise GitError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def collapse(text):
    return " ".join(text.split())


def parse_entry(path, text):
    """Return (entry, errors). entry is None when the file cannot be read as an entry at all."""
    name = path.rsplit("/", 1)[-1]
    m = FILE_NAME.fullmatch(name)
    if not m:
        return None, [f"{path}: file name must be <yyyy-mm-dd>-[<issue>-]<slug>.md (lowercase slug)"]
    date, file_issue, slug = m.groups()
    errors = []
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        errors.append(f"{path}: {date} is not a calendar date")
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    if len(lines) < 8:
        return None, errors + [f"{path}: too short — needs a title, the four field lines, and sections"]
    entry = {"path": path, "date": date, "file_issue": file_issue, "slug": slug, "issue": None, "branch": None, "type": None}

    if not lines[0].startswith("# ") or not lines[0][2:].strip():
        errors.append(f"{path}: line 1 must be '# <title>'")
    entry["title"] = lines[0][2:].strip()
    for i in (1, 6):
        if lines[i]:
            errors.append(f"{path}: line {i + 1} must be blank")

    if lines[2] != "- **Status:** Pending":
        errors.append(f"{path}: line 3 must be '- **Status:** Pending'")
    t = TYPE_LINE.fullmatch(lines[3])
    if not t or t.group(1) not in TYPES:
        errors.append(f"{path}: line 4 must be '- **Type:** <{'|'.join(TYPES)}>'")
    else:
        entry["type"] = t.group(1)
    i = ISSUE_LINE.fullmatch(lines[4])
    if not i:
        errors.append(f"{path}: line 5 must be '- **Issue:** [#<n>](https://github.com/<owner>/<repo>/issues/<n>)' or '- **Issue:** none'")
    elif i.group(1):
        if i.group(1) != i.group(4):
            errors.append(f"{path}: Issue link text #{i.group(1)} does not match its URL (#{i.group(4)})")
        entry["issue"] = (i.group(2), i.group(3), i.group(1))
    if i and (entry["issue"] and entry["issue"][2]) != file_issue:
        expected = entry["issue"][2] if entry["issue"] else "no issue segment"
        errors.append(f"{path}: file-name issue segment ({file_issue or 'none'}) must match the Issue line ({expected})")
    b = BRANCH_LINE.fullmatch(lines[5])
    if not b:
        errors.append(f"{path}: line 6 must be '- **Branch:** `feature/<branch-name>`'")
    else:
        entry["branch"] = b.group(1)

    sections, current, fenced = [], None, False
    for line in lines[7:]:
        if FENCE.match(line.lstrip()):
            fenced = not fenced
        if not fenced and line.startswith("# "):
            errors.append(f"{path}: only line 1 may be a level-1 heading")
        elif not fenced and line.startswith("## "):
            current = [line[3:].strip(), []]
            sections.append(current)
        elif current is None:
            if line:
                errors.append(f"{path}: text before the first '## ' section")
        else:
            current[1].append(line)
    order = [n for n, _ in SECTIONS]
    names = [s[0] for s in sections]
    for n in names:
        if n not in order:
            errors.append(f"{path}: unknown section '## {n}' (allowed: {', '.join(order)})")
        elif names.count(n) > 1:
            errors.append(f"{path}: section '## {n}' appears more than once")
    known = [order.index(n) for n in names if n in order]
    if known != sorted(known):
        errors.append(f"{path}: sections must appear in the order {', '.join(order)}")
    for n, required in SECTIONS:
        if required and n not in names and not (n == "How to test" and date < CUTOFF):
            errors.append(f"{path}: missing required section '## {n}'")
    entry["sections"] = {}
    for n, body in sections:
        content = "\n".join(body).strip("\n")
        if not content.strip():
            errors.append(f"{path}: section '## {n}' is empty")
        if n in SINGLE_PARAGRAPH and ("\n\n" in content or re.search(r"^\s*([-*+]|\d+\.)\s", content, re.M)):
            errors.append(f"{path}: section '## {n}' must be a single paragraph (no blank lines or lists)")
        entry["sections"].setdefault(n, content)
    return entry, errors


def check_feature_branch(entry, branch, where):
    m = FEATURE_BRANCH.fullmatch(branch)
    if not m:
        return [f"{where}: '{branch}' is not a valid feature branch name (feature/[<issue>-]<slug>, lowercase)"]
    errors = []
    if m.group(2) != entry["slug"]:
        errors.append(f"{where}: branch slug '{m.group(2)}' does not match the file-name slug '{entry['slug']}'")
    if m.group(1) and m.group(1) != entry["file_issue"]:
        errors.append(f"{where}: branch issue #{m.group(1)} does not match the entry's issue ({entry['file_issue'] or 'none'})")
    return errors


def origin_repo():
    try:
        m = REMOTE.search(git("remote", "get-url", "origin").strip().removesuffix(".git").removesuffix("/"))
    except GitError:
        return None
    return f"{m.group(1)}/{m.group(2)}" if m else None


def unreleased_files(rev):
    out = git("ls-tree", "-r", "--name-only", rev, "--", UNRELEASED)
    return {p for p in out.splitlines() if p and p != UNRELEASED + ".gitkeep"}


def discover(base, mode):
    """Return (mode, [(path, text)]) for the entries this branch owns."""
    mb = git("merge-base", base, "HEAD").strip()
    at_base, at_head = unreleased_files(mb), unreleased_files("HEAD")
    pending = sorted(at_head - at_base)
    if mode == "pending" or (mode == "auto" and pending):
        return "pending", mb, [(p, git("show", f"HEAD:{p}")) for p in pending]
    added = git("log", "--no-renames", "--diff-filter=A", "--name-only", "--format=", f"{mb}..HEAD", "--", UNRELEASED)
    shipped = sorted({p for p in added.splitlines() if p} - at_head - at_base - {UNRELEASED + ".gitkeep"})
    result = []
    for p in shipped:
        deleted_in = git("log", "--no-renames", "--diff-filter=D", "--format=%H", "-1", f"{mb}..HEAD", "--", p).strip()
        if not deleted_in:
            raise GitError(f"{p} was added on this branch but removed only by a merge commit; compile it in a regular commit")
        result.append((p, git("show", f"{deleted_in}^:{p}")))
    return "shipped", mb, result


def compiled_blocks(changelog_text):
    blocks, current = {}, None
    for line in changelog_text.replace("\r\n", "\n").split("\n"):
        if line.startswith("### ") or line.startswith("## "):
            current = None
        if line.startswith("### "):
            current = blocks.setdefault(line[4:].rstrip(), [])
            current.append([])
        elif current is not None:
            current[-1].append(line.rstrip())
    return blocks


def check_compiled(entry, head_blocks, base_blocks, repo, pr):
    where = entry["path"]
    heading = f"{entry['date']} — {entry['title']}"
    found = head_blocks.get(heading, [])
    if len(found) <= len(base_blocks.get(heading, [])):
        return [f"{where}: CHANGELOG.md has no new compiled block '### {heading}'"]
    body = [line for line in found[-1] if line]
    errors = []
    issue = entry["issue"]
    issue_line = f"- **Issue:** [#{issue[2]}](https://github.com/{issue[0]}/{issue[1]}/issues/{issue[2]})" if issue else "- **Issue:** none"
    expected = ["- **Status:** Approved", f"- **Type:** {entry['type']}", issue_line]
    if body[:3] != expected:
        errors.append(f"{where}: compiled block must start with {expected} (found {body[:3]})")
    m = PR_LINE.fullmatch(body[3]) if len(body) > 3 else None
    if not m:
        errors.append(f"{where}: compiled block line 4 must be the '- **Pull request:** [#<n>](...) · [Files changed](...)' line")
    else:
        numbers = {m.group(1), m.group(4), m.group(7)}
        if len(numbers) != 1 or (pr and numbers - {"<n>", str(pr)}):
            errors.append(f"{where}: Pull request links must all be #{pr or '<n>'} (or the <n> placeholder), found {sorted(numbers)}")
        repos = {f"{m.group(2)}/{m.group(3)}", f"{m.group(5)}/{m.group(6)}"}
        if repo and repos != {repo}:
            errors.append(f"{where}: Pull request links point at {sorted(repos)}, expected {repo}")
    text = "\n".join(body[4:])
    tm = re.fullmatch(r"\*\*What changed:\*\* (.+?)\n\*\*Why:\*\* (.+)", text, re.S)
    if not tm:
        errors.append(f"{where}: compiled block must end with '**What changed:** …' then '**Why:** …' and nothing else")
    else:
        for label, got in (("What changed", tm.group(1)), ("Why", tm.group(2))):
            if collapse(got) != collapse(entry["sections"].get(label, "")):
                errors.append(f"{where}: compiled '**{label}:**' text differs from the entry's '## {label}' section")
    return errors


def load(args):
    branch = args.branch or git("branch", "--show-current").strip()
    if not branch:
        raise GitError("HEAD is detached; pass --branch <name>")
    mode, mb, files = discover(args.base, args.mode)
    entries, errors = [], []
    for path, text in files:
        entry, errs = parse_entry(path, text)
        errors += errs
        if entry:
            entries.append(entry)
            if entry["branch"]:
                errors += check_feature_branch(entry, entry["branch"], path)
                if FEATURE_BRANCH.fullmatch(branch) and entry["branch"] != branch:
                    errors.append(f"{path}: Branch line is '{entry['branch']}', expected '{branch}'")
    if FEATURE_BRANCH.fullmatch(branch):
        if len(files) != 1:
            listed = ", ".join(p for p, _ in files) or "none"
            errors.append(f"{branch}: a feature branch must own exactly one {mode} entry, found {len(files)} ({listed})")
    elif RELEASE_BRANCH.fullmatch(branch):
        if not files:
            errors.append(f"{branch}: a release branch must carry at least one {mode} entry")
    else:
        errors.append(f"{branch}: changelog entries are only valid on feature/* or release/<yyyy-mm-dd>[-<n>] branches")
    return branch, mode, mb, entries, errors


def cmd_check(args):
    branch, mode, mb, entries, errors = load(args)
    repo = args.repo or origin_repo()
    if mode == "shipped" and entries:
        head_blocks = compiled_blocks(git("show", "HEAD:CHANGELOG.md"))
        try:
            base_blocks = compiled_blocks(git("show", f"{mb}:CHANGELOG.md"))
        except GitError:
            base_blocks = {}
        for entry in entries:
            errors += check_compiled(entry, head_blocks, base_blocks, repo, args.pr)
    if errors:
        print(f"changelog check FAILED ({mode}, {branch}):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"changelog check passed ({mode}, {branch}): {', '.join(e['path'] for e in entries)}")
    return 0


def compiled_text(entry, repo, pr):
    n = pr or "<n>"
    issue = entry["issue"]
    issue_line = f"- **Issue:** [#{issue[2]}](https://github.com/{issue[0]}/{issue[1]}/issues/{issue[2]})" if issue else "- **Issue:** none"
    return "\n".join([
        f"### {entry['date']} — {entry['title']}",
        "",
        f"- **Type:** {entry['type']}",
        issue_line,
        f"- **Pull request:** [#{n}](https://github.com/{repo}/pull/{n}) · [Files changed](https://github.com/{repo}/pull/{n}/files)",
        "",
        f"**What changed:** {collapse(entry['sections']['What changed'])}",
        "",
        f"**Why:** {collapse(entry['sections']['Why'])}",
    ])


def closes(entry, repo):
    issue = entry["issue"]
    if not issue:
        return None
    return f"Closes #{issue[2]}" if f"{issue[0]}/{issue[1]}" == repo else f"Closes {issue[0]}/{issue[1]}#{issue[2]}"


CHECKLIST = """## Checklist

- [ ] Tests added or updated
- [ ] Docs updated in this PR
- [ ] Migrations and rollback considered
- [ ] Security and permissions reviewed"""


def render_single(entry, repo, pr):
    s = entry["sections"]
    parts = [f"## Summary\n\n{s['What changed']}", f"## Why\n\n{s['Why']}"]
    if closes(entry, repo):
        parts[-1] += f"\n\n{closes(entry, repo)}"
    if "Approach" in s:
        parts.append(f"## Approach\n\n{s['Approach']}")
    parts.append(f"## How to test\n\n{s.get('How to test', 'Not specified in the changelog entry.')}")
    if "Review focus" in s:
        parts.append(f"## Review focus\n\n{s['Review focus']}")
    parts += [f"## Changelog\n\n{compiled_text(entry, repo, pr)}", CHECKLIST]
    return "\n\n".join(parts) + "\n"


def render_release(entries, repo, pr):
    summary = "\n".join(f"- **{e['title']}** — {collapse(e['sections']['What changed'])}" for e in entries)
    features = []
    for e in entries:
        s = e["sections"]
        block = [f"### {e['title']}", f"#### Why\n\n{s['Why']}"]
        if closes(e, repo):
            block[-1] += f"\n\n{closes(e, repo)}"
        if "Approach" in s:
            block.append(f"#### Approach\n\n{s['Approach']}")
        block.append(f"#### How to test\n\n{s.get('How to test', 'Not specified in the changelog entry.')}")
        if "Review focus" in s:
            block.append(f"#### Review focus\n\n{s['Review focus']}")
        features.append("\n\n".join(block))
    changelog = "\n\n".join(compiled_text(e, repo, pr) for e in entries)
    parts = [f"## Summary\n\n{summary}", "## Features\n\n" + "\n\n".join(features), f"## Changelog\n\n{changelog}", CHECKLIST]
    return "\n\n".join(parts) + "\n"


def cmd_pr_body(args):
    branch, mode, _, entries, errors = load(args)
    if errors:
        print("cannot render the PR body — fix these first (run `changelog.py check`):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    repo = args.repo or origin_repo()
    if not repo:
        print("cannot infer <owner>/<repo> from the origin remote; pass --repo", file=sys.stderr)
        return 2
    entries.sort(key=lambda e: e["path"])
    sys.stdout.write(render_single(entries[0], repo, args.pr) if FEATURE_BRANCH.fullmatch(branch) else render_release(entries, repo, args.pr))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Validate changelog entries and render PR bodies (changelog skill).")
    sub = p.add_subparsers(dest="command", required=True)
    for name, help_text in (("check", "validate the entries this branch owns"), ("pr-body", "print the PR body rendered from this branch's entries")):
        s = sub.add_parser(name, help=help_text)
        s.add_argument("--base", default="origin/main", help="base ref the PR targets (default: origin/main)")
        s.add_argument("--branch", help="branch name (default: current branch; required on a detached HEAD)")
        s.add_argument("--mode", choices=("auto", "pending", "shipped"), default="auto",
                       help="pending: entries still in changelog/unreleased/; shipped: entries compiled into CHANGELOG.md")
        s.add_argument("--repo", help="<owner>/<repo> (default: parsed from the origin remote)")
        s.add_argument("--pr", type=int, help="PR number the compiled links must use (the <n> placeholder is also accepted)")
    args = p.parse_args(argv)
    try:
        return cmd_check(args) if args.command == "check" else cmd_pr_body(args)
    except GitError as e:
        print(f"changelog.py: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
