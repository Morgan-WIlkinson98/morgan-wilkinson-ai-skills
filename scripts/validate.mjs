#!/usr/bin/env node
// Validates the Devin plugin structure. Exits non-zero on any failed check.
import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
let failures = 0;

function check(cond, msg) {
  if (cond) {
    console.log(`  ok: ${msg}`);
  } else {
    console.error(`FAIL: ${msg}`);
    failures++;
  }
}

function frontmatter(path) {
  const src = readFileSync(path, 'utf8');
  if (!src.startsWith('---')) return null;
  const end = src.indexOf('\n---', 3);
  if (end === -1) return null;
  return src.slice(3, end);
}

// --- Manifest ---
const manifestPath = join(root, '.devin-plugin', 'plugin.json');
check(existsSync(manifestPath), '.devin-plugin/plugin.json exists');

if (existsSync(manifestPath)) {
  let manifest;
  try {
    manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
    check(true, 'plugin.json parses as JSON');
  } catch (e) {
    check(false, `plugin.json parses as JSON (${e.message})`);
    manifest = {};
  }
  check(
    typeof manifest.name === 'string' && /^[a-z0-9]+([-.][a-z0-9]+)*$/.test(manifest.name),
    `manifest name "${manifest.name}" is a valid plugin namespace`
  );
}

// --- Always-on rules ---
check(existsSync(join(root, 'AGENTS.md')), 'AGENTS.md exists (always-on rules)');

// --- Hooks ---
const hooksPath = join(root, 'hooks.json');
if (existsSync(hooksPath)) {
  try {
    const hooks = JSON.parse(readFileSync(hooksPath, 'utf8'));
    check(true, 'hooks.json parses as JSON');
    for (const [event, groups] of Object.entries(hooks)) {
      check(Array.isArray(groups), `hooks.json ${event} is an array of matcher groups`);
      for (const h of (Array.isArray(groups) ? groups : []).flatMap((g) => g.hooks ?? [])) {
        for (const m of h.command?.matchAll(/\/(hooks\/[\w.-]+)/g) ?? []) {
          check(existsSync(join(root, m[1])), `hooks.json ${event} script ${m[1]} exists`);
        }
      }
    }
  } catch (e) {
    check(false, `hooks.json parses as JSON (${e.message})`);
  }
}

// --- Skills ---
const skillsDir = join(root, 'skills');
if (existsSync(skillsDir)) {
  for (const entry of readdirSync(skillsDir, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const skillPath = join(skillsDir, entry.name, 'SKILL.md');
    check(existsSync(skillPath), `skills/${entry.name}/SKILL.md exists`);
    if (existsSync(skillPath)) {
      const fm = frontmatter(skillPath);
      check(
        fm !== null && /^name:/m.test(fm) && /^description:/m.test(fm),
        `skills/${entry.name}/SKILL.md has name + description frontmatter`
      );
    }
  }
}

// --- Triggered rules ---
const rulesDir = join(root, 'rules');
if (existsSync(rulesDir)) {
  for (const f of readdirSync(rulesDir)) {
    if (!f.endsWith('.md')) continue;
    const fm = frontmatter(join(rulesDir, f));
    check(
      fm !== null && /^trigger:/m.test(fm) && /^description:/m.test(fm),
      `rules/${f} has trigger + description frontmatter`
    );
  }
}

// --- Changelog ---
const changelogPath = join(root, 'CHANGELOG.md');
if (existsSync(changelogPath)) {
  const cl = readFileSync(changelogPath, 'utf8');
  check(
    !/^(?:<{7}|={7}|>{7})(?:\s|$)/m.test(cl),
    'CHANGELOG.md has no merge-conflict markers'
  );
  const targetsMain =
    process.env.GITHUB_BASE_REF === 'main' || process.env.GITHUB_REF_NAME === 'main';
  if (targetsMain) {
    check(
      !/\[#<n>\]|\/pull\/<n>\b/.test(cl),
      'CHANGELOG.md has no unresolved #<n> PR placeholders'
    );
    const unreleasedDir = join(root, 'changelog', 'unreleased');
    const pending = existsSync(unreleasedDir)
      ? readdirSync(unreleasedDir).filter((f) => f.endsWith('.md') && !f.startsWith('.'))
      : [];
    check(
      pending.length === 0,
      `changelog/unreleased/ has no uncompiled entries (${pending.join(', ') || 'clean'})`
    );
  }
}

if (failures > 0) {
  console.error(`\n${failures} check(s) failed`);
  process.exit(1);
}
console.log('\nAll checks passed');
