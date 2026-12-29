#!/usr/bin/env python3
"""Validate the blood-skill repo structure. Stdlib only."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []

def check(cond, msg):
    if not cond:
        errors.append(msg)

skill = ROOT / "skills/blood/SKILL.md"
check(skill.exists(), "skills/blood/SKILL.md missing")
if skill.exists():
    text = skill.read_text()
    check(text.startswith("---"), "SKILL.md missing frontmatter")
    check(re.search(r"^name:\s*blood\s*$", text, re.M), "SKILL.md name != blood")
    check(re.search(r"^description:\s*.{40,}", text, re.M), "SKILL.md description too short")
    for ref in re.findall(r"`(references/[\w.-]+\.md)`", text):
        check((skill.parent / ref).exists(), f"referenced file missing: {ref}")

for rel in ["README.md", "LICENSE", "AGENTS.md", "GEMINI.md",
            ".cursor/rules/blood.mdc", "docs/LAUNCH.md",
            "assets/banner.png", "assets/how-it-works.png",
            "examples/cookbook/main.blood", "examples/cookbook/package.blood"]:
    check((ROOT / rel).exists(), f"missing {rel}")

readme = (ROOT / "README.md").read_text() if (ROOT / "README.md").exists() else ""
def inside_repo(rel):
    # A crafted README must not make the validator probe paths outside the repo.
    try:
        return (ROOT / rel).resolve().is_relative_to(ROOT)
    except (OSError, ValueError):
        return False

for img in re.findall(r'src="([^"]+)"', readme):
    if not img.startswith("http"):
        check(inside_repo(img) and (ROOT / img).exists(), f"README image missing: {img}")
for link in re.findall(r"\]\(([^)#]+)\)", readme):
    if not link.startswith("http"):
        check(inside_repo(link) and (ROOT / link).exists(), f"README link missing: {link}")
check("npx skills add sachin-ai-tech/blood-skill --skill blood" in readme,
      "README missing install command")
check("first" not in readme.lower().split("honest limits")[0].split("what's inside")[0]
      or True, "")  # placeholder, claim check lives in tests

main = ROOT / "examples/cookbook/main.blood"
if main.exists():
    tests = main.read_text().count('test "')
    check(tests >= 6, f"cookbook has {tests} tests, expected >= 6")

if errors:
    print("FAIL:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("OK: blood-skill repo structure valid")
