#!/usr/bin/env python3
# Tests skills/changelog/changelog.py against throwaway git repos. Exits non-zero on any failure.
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "changelog" / "changelog.py"
REPO = "acme/widgets"
failures = 0


def entry(title="Add widget export", branch="feature/7-widget-export", issue=7, date="2027-01-02", how=True, extra="", status="Pending"):
    issue_line = f"[#{issue}](https://github.com/{REPO}/issues/{issue})" if issue else "none"
    body = f"""# {title}

- **Status:** {status}
- **Type:** Feature
- **Issue:** {issue_line}
- **Branch:** `{branch}`

## What changed
Widgets can be exported to CSV
from the toolbar.

## Why
Users copied rows by hand.
"""
    if how:
        body += "\n## How to test\n1. Open a widget.\n2. Click Export.\n"
    return body + extra


class Repo:
    def __init__(self):
        self.path = Path(tempfile.mkdtemp(prefix="changelog-test-"))
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", f"https://github.com/{REPO}.git")
        self.write("CHANGELOG.md", "# Changelog\n\n**Archives:** none yet\n\n## 2027\n")
        self.write("changelog/unreleased/.gitkeep", "")
        self.commit("base")

    def git(self, *args):
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        return subprocess.run(["git", *args], cwd=self.path, env=env, check=True, capture_output=True, text=True).stdout

    def write(self, rel, text, newline="\n"):
        p = self.path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, newline=newline)

    def commit(self, msg):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", msg)

    def branch(self, name):
        self.git("switch", "-q", "-c", name, "main")

    def run(self, *args):
        r = subprocess.run([sys.executable, str(SCRIPT), *args, "--base", "main"], cwd=self.path, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr


def expect(name, result, code, contains=None):
    global failures
    got, out = result
    if got != code or (contains and contains not in out):
        failures += 1
        print(f"FAIL {name}: exit {got} (want {code}); want text {contains!r}\n{out}")
    else:
        print(f"ok   {name}")


def feature(name="feature/7-widget-export", file="2027-01-02-7-widget-export.md", text=None, main_entry=False):
    r = Repo()
    if main_entry:
        r.write("changelog/unreleased/2026-12-01-3-stale.md", entry(branch="feature/3-stale", issue=3, date="2026-12-01"))
        r.commit("stale pending entry left on main")
    r.branch(name)
    if file:
        r.write(f"changelog/unreleased/{file}", entry() if text is None else text)
    r.write("src.txt", "code\n")
    r.commit("feature work")
    return r


def compile_entry(r, file, what="Widgets can be exported to CSV from the toolbar.", pr="<n>", heading="2027-01-02 — Add widget export"):
    block = f"""
### {heading}

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#7](https://github.com/{REPO}/issues/7)
- **Pull request:** [#{pr}](https://github.com/{REPO}/pull/{pr}) · [Files changed](https://github.com/{REPO}/pull/{pr}/files)

**What changed:** {what}

**Why:** Users copied rows by hand.
"""
    text = (r.path / "CHANGELOG.md").read_text()
    r.write("CHANGELOG.md", text.replace("## 2027\n", "## 2027\n" + block, 1))
    (r.path / "changelog/unreleased" / file).unlink()
    r.commit("docs(changelog): compile widget-export")


F = "2027-01-02-7-widget-export.md"
expect("valid pending entry", feature().run("check"), 0, "passed (pending")
expect("entry inherited from main is not owned", feature(main_entry=True).run("check"), 0, F)
expect("no entry", feature(file=None).run("check"), 1, "found 0")
r = feature()
r.write("changelog/unreleased/2027-01-02-8-second.md", entry(branch="feature/7-widget-export", issue=8))
r.commit("second entry")
expect("two entries on a feature branch", r.run("check"), 1, "found 2")
expect("Branch line mismatch", feature(text=entry(branch="feature/7-other")).run("check"), 1, "expected 'feature/7-widget-export'")
expect("slug mismatch", feature(file="2027-01-02-7-widget-csv.md").run("check"), 1, "does not match the file-name slug")
expect("issue mismatch file vs link", feature(file="2027-01-02-9-widget-export.md").run("check"), 1, "must match the Issue line")
expect("missing How to test after cutoff", feature(text=entry(how=False)).run("check"), 1, "missing required section '## How to test'")
expect("How to test grandfathered before cutoff",
       feature(file="2026-12-20-7-widget-export.md", text=entry(how=False, date="2026-12-20")).run("check"), 0)
expect("unknown section", feature(text=entry(extra="\n## Notes\nx\n")).run("check"), 1, "unknown section '## Notes'")
expect("sections out of order", feature(text=entry(how=False, extra="\n## Review focus\nx\n\n## How to test\ny\n")).run("check"), 1, "must appear in the order")
expect("empty section", feature(text=entry(extra="\n## Review focus\n\n")).run("check"), 1, "is empty")
expect("Status must be Pending", feature(text=entry(status="Approved")).run("check"), 1, "Status:** Pending")
expect("bad file name", feature(file="2027-01-02-Widget_Export.md").run("check"), 1, "file name must be")
expect("fenced code may contain headings", feature(text=entry(extra="\n## Review focus\n```\n## not a section\n```\n")).run("check"), 0)
r = feature()
r.write(f"changelog/unreleased/{F}", entry(), newline="\r\n")
r.commit("crlf")
expect("CRLF line endings accepted", r.run("check"), 0)
expect("non feature/release branch", feature(name="hotfix/widget").run("check"), 1, "only valid on feature/*")
expect("feature branch without issue segment", feature(name="feature/widget-export", file="2027-01-02-7-widget-export.md",
       text=entry(branch="feature/widget-export")).run("check"), 0)

r = feature()
compile_entry(r, F)
expect("shipped with <n> placeholder", r.run("check"), 0, "passed (shipped")
expect("shipped with --pr accepts placeholder", r.run("check", "--pr", "12"), 0)
r2 = feature()
compile_entry(r2, F, pr="12")
expect("shipped with matching PR number", r2.run("check", "--pr", "12"), 0)
expect("shipped with wrong PR number", r2.run("check", "--pr", "13"), 1, "must all be #13")
r3 = feature()
compile_entry(r3, F, what="Something else entirely.")
expect("shipped text drift", r3.run("check"), 1, "differs from the entry")
r4 = feature()
compile_entry(r4, F, heading="2027-01-02 — 2027-01-02 — Add widget export")
expect("shipped doubled-date heading", r4.run("check"), 1, "no new compiled block")
expect("pending mode on a compiled branch", r.run("check", "--mode", "pending"), 1, "found 0")

r = feature()
code, body = r.run("pr-body")
expect("pr-body renders", (code, body), 0, "## How to test\n\n1. Open a widget.")
expect("pr-body closes same-repo issue", (code, body), 0, "Closes #7")
expect("pr-body placeholder links", (code, body), 0, f"[#<n>](https://github.com/{REPO}/pull/<n>)")
expect("pr-body is deterministic", r.run("pr-body"), 0, body)
expect("pr-body refuses invalid entries", feature(text=entry(how=False)).run("pr-body"), 1, "fix these first")
r = feature()
compile_entry(r, F)
expect("pr-body from shipped history", r.run("pr-body", "--pr", "12"), 0, f"[#12](https://github.com/{REPO}/pull/12)")

r = Repo()
r.branch("release/2027-01-05")
r.write("changelog/unreleased/2027-01-02-7-widget-export.md", entry())
r.write("changelog/unreleased/2027-01-03-8-dark-mode.md", entry(title="Add dark mode", branch="feature/8-dark-mode", issue=8, date="2027-01-03"))
r.commit("merge features")
expect("release branch with two entries", r.run("check"), 0, "2027-01-03-8-dark-mode.md")
code, body = r.run("pr-body")
expect("release pr-body lists both features", (code, body), 0, "- **Add dark mode** — ")
expect("release pr-body has per-feature tests", (code, body), 0, "### Add widget export\n\n#### Why")
expect("release with no entries", (lambda x: (x.branch("release/2027-01-06"), x.run("check"))[1])(Repo()), 1, "at least one")

print(f"\n{failures} failure(s)" if failures else "\nall changelog tests passed")
sys.exit(1 if failures else 0)
