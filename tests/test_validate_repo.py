import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def test_validator_passes():
    r = subprocess.run([sys.executable, str(ROOT / "scripts/validate_repo.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr

def test_no_first_or_only_claims():
    for f in [ROOT / "README.md", ROOT / "skills/blood/SKILL.md"]:
        t = f.read_text().lower()
        for bad in ["the first skill", "the only skill", "first-ever", "world's first"]:
            assert bad not in t, f"{f} claims {bad!r}"

def test_images_reasonable():
    for f in ["assets/banner.png", "assets/how-it-works.png"]:
        p = ROOT / f
        assert p.exists() and 5_000 < p.stat().st_size < 2_000_000, f
        assert p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", f

def test_skill_frontmatter():
    t = (ROOT / "skills/blood/SKILL.md").read_text()
    assert t.startswith("---\nname: blood\n"), "frontmatter"
    assert "v0.0.25" in t, "version pin missing"
