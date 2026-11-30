"""claude.ai sahifasidan mustaqil sayt yasaydi: python slide_bot/artifact/build_site.py -> docs/index.html"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEAD = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="Mavzuni yozing: AI tayyor PowerPoint taqdimot yasab beradi. Bepul.">
<style>html{-webkit-text-size-adjust:100%}[hidden]{display:none!important}img{max-width:100%}</style>
</head><body>
"""
src = (Path(__file__).parent / "slayd-ai.html").read_text(encoding="utf-8")
out = ROOT / "docs"
out.mkdir(exist_ok=True)
(out / "index.html").write_text(HEAD + src + "\n</body></html>\n", encoding="utf-8")
(out / ".nojekyll").touch()
print("docs/index.html", len(src))
