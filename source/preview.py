"""Publishes site/ as a noindex preview on GitHub Pages.  Run: python source/preview.py"""
import shutil, subprocess, tempfile
from pathlib import Path

from content import DOMAIN

ROOT = Path(__file__).resolve().parent.parent
PREVIEW = "https://skysystem97-tech.github.io/gayatri-silicone-website"
git = lambda *a, cwd=ROOT: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "site"
    shutil.copytree(ROOT / "site", out, ignore=shutil.ignore_patterns(".htaccess", "robots.txt", "sitemap.xml", "llms.txt"))
    for f in out.glob("*.html"):
        t = f.read_text(encoding="utf-8").replace(DOMAIN, PREVIEW).replace('<base href="/">', f'<base href="{PREVIEW}/">').replace('<meta name="robots" content="noindex">', "")
        assert t.count('<meta charset="utf-8">') == 1, f.name
        f.write_text(t.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex">'), encoding="utf-8", newline="\n")
    (out / ".nojekyll").touch()
    git("init", "-q", "-b", "gh-pages", cwd=out)
    for k in ("user.name", "user.email"):
        git("config", k, git("config", k), cwd=out)
    git("-c", "core.safecrlf=false", "add", "-A", cwd=out)
    git("commit", "-q", "-m", "Preview of " + git("rev-parse", "--short", "HEAD"), cwd=out)
    git("push", "-q", "--force", git("remote", "get-url", "origin"), "gh-pages", cwd=out)  # this branch only ever holds the preview
print("Preview pushed:", PREVIEW + "/")
