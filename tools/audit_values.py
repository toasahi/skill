#!/usr/bin/env python3
"""Match every number in a skill file to file:line in nautipath-app at one or more git refs.

When the skill has a level-2 heading that names Nautipath, each value in that section's 値 column
must sit on its cited path:line, and the script exits 1 on any mismatch.
Otherwise (the previous skill.md) every number on a line that names Nautipath is searched for.

Usage: audit_values.py SKILL_MD NAUTIPATH_REPO REF [OLD_REF ...] > report.md
"""
import re
import subprocess
import sys

ROOT = "apps/mobile/"
PATH_RE = re.compile(r"`((?:presentation|docs)/[\w./-]+)`")
HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}\b")
ASSIGN_RE = re.compile(r"`([A-Z_][A-Z0-9_]*) = ([\d.]+)`")
UNIT_RE = re.compile(r"(?<![\w.#-])(-?\d+(?:\.\d+)?)\s*(ms|秒|px|倍|%|°)")
FLOAT_RE = re.compile(r"(?<![\w.#-])(\d+\.\d+)(?![\d%])")
CALL_RE = re.compile(r"`([A-Za-z]+\.[a-z]+\([^`]*\))`")


def git_grep(repo, ref, pattern, paths):
	cmd = ["git", "-C", repo, "grep", "-n", "-I", "-P", pattern, ref, "--"] + (paths or [ROOT + "presentation"])
	out = subprocess.run(cmd, capture_output=True, text=True).stdout
	hits = []
	for line in out.splitlines():
		_, path, lineno, *_ = line.split(":", 3)
		if "/__tests__/" in path or ".test." in path:
			continue
		hits.append(f"{path.removeprefix(ROOT)}:{lineno}")
	return hits


def num_pattern(text):
	value = float(text)
	forms = {text}
	if value.is_integer():
		n = int(value)
		forms.add(str(n))
		if n >= 1000:
			forms.add(f"{n:_}")
	return r"(?<![\w.])(?:" + "|".join(re.escape(f) for f in sorted(forms)) + r")(?![\d])"


def tokens(line):
	for m in HEX_RE.finditer(line):
		yield m.group(0), "(?i)" + re.escape(m.group(0))
	for m in ASSIGN_RE.finditer(line):
		yield f"{m.group(1)} = {m.group(2)}", re.escape(m.group(1)) + r"\s*=\s*" + re.escape(m.group(2))
	for m in CALL_RE.finditer(line):
		yield m.group(1), re.escape(m.group(1))
	seen = set()
	for m in UNIT_RE.finditer(line):
		raw, unit = m.group(1), m.group(2)
		value = float(raw)
		label = raw + unit
		if unit == "秒":
			yield label, num_pattern(str(int(value * 1000)) if (value * 1000).is_integer() else raw)
		elif unit == "%":
			yield label, num_pattern(f"{value / 100:g}") + "|" + num_pattern(raw)
		else:
			yield label, num_pattern(raw.lstrip("-"))
		seen.add(raw)
	for m in FLOAT_RE.finditer(line):
		if m.group(1) not in seen and not ASSIGN_RE.search(line[max(0, m.start() - 40):m.end() + 2]):
			yield m.group(1), num_pattern(m.group(1))


CITE_RE = re.compile(r"`((?:presentation)/[\w./-]+):(\d+)`")
VALUE_RE = re.compile(r"#[0-9A-Fa-f]{6}\b|rgba\([^)]*\)")


def git_show_lines(repo, ref, path):
	out = subprocess.run(["git", "-C", repo, "show", f"{ref}:{ROOT}{path}"], capture_output=True, text=True)
	return out.stdout.splitlines() if out.returncode == 0 else None


def audit_cited_tables(lines, repo, ref):
	"""Rows in the Nautipath section that cite path:line. Each value in the 値 column must be on that line or just below it."""
	commit = subprocess.run(["git", "-C", repo, "rev-parse", "--short", ref], capture_output=True, text=True).stdout.strip()
	print(f"# Value audit\n\nnautipath-app {ref} = `{commit}`. Each value in a 値 column must sit on its cited line, or on the lines just below it for a list of values.\n")
	print("| skill line | value | cited | found at | status |\n|---|---|---|---|---|")
	counts = {}
	section = False
	value_col = None
	for i, line in enumerate(lines, 1):
		if line.startswith("## "):
			section = "Nautipath" in line
		if not section or not line.startswith("|"):
			continue
		cells = [c.strip() for c in line.strip("|").split("|")]
		if "値" in cells:
			value_col = cells.index("値")
			continue
		cite = CITE_RE.search(line)
		if not cite or value_col is None:
			continue
		path, n = cite.group(1), int(cite.group(2))
		src = git_show_lines(repo, ref, path)
		values = VALUE_RE.findall(cells[value_col])
		for v in values:
			window = range(n, n + len(values) + 2)
			hit = next((k for k in window if src and k <= len(src) and v.lower() in src[k - 1].lower().replace(" ", "")), None)
			status = "ok" if hit else "MISMATCH"
			counts[status] = counts.get(status, 0) + 1
			print(f"| {i} | `{v}` | `{path}:{n}` | {f'`{path}:{hit}`' if hit else '—'} | {status} |")
	print("\n## Totals\n")
	for k, v in sorted(counts.items()):
		print(f"- {k}: {v}")
	return counts.get("MISMATCH", 0)


def main():
	skill, repo, *refs = sys.argv[1:]
	lines = open(skill, encoding="utf-8").read().splitlines()
	if any(l.startswith("## ") and "Nautipath" in l for l in lines):
		sys.exit(1 if audit_cited_tables(lines, repo, refs[0]) else 0)
	head = refs[0]
	print(f"# Value audit\n\nRefs: {', '.join(refs)} (first is the current one).\n")
	print("| skill line | value | " + " | ".join(refs) + " | status |")
	print("|---|---|" + "---|" * len(refs) + "---|")
	counts = {}
	cited = []
	for i, line in enumerate(lines, 1):
		if line.startswith("- **") or line.startswith("### "):
			cited = []
		found_paths = [ROOT + p for p in PATH_RE.findall(line) if p.startswith("presentation/")]
		if found_paths:
			cited = sorted(set(cited + found_paths))
		if not ("Nautipath" in line or line.startswith("|")):
			continue
		for label, pattern in tokens(line):
			cells = []
			results = []
			for ref in refs:
				hits = git_grep(repo, ref, pattern, cited) if cited else []
				scope = "cited"
				if not hits:
					hits = git_grep(repo, ref, pattern, None)
					scope = "elsewhere"
				results.append((hits, scope))
				cells.append(("; ".join(hits[:2]) + (" …" if len(hits) > 2 else "")) if hits else "—")
			now_hits, now_scope = results[0]
			old_hit = any(h for h, _ in results[1:])
			if now_hits:
				status = "ok" if now_scope == "cited" or not cited else "found outside cited file"
			else:
				status = "CHANGED since old ref" if old_hit else "NOT FOUND"
			counts[status] = counts.get(status, 0) + 1
			print(f"| {i} | `{label}` | " + " | ".join(cells) + f" | {status} |")
	print("\n## Totals\n")
	for k, v in sorted(counts.items()):
		print(f"- {k}: {v}")


if __name__ == "__main__":
	main()
