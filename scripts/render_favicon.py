"""Render the portfolio's Figtree ns identity as self-contained favicon assets.

Uses already installed local FontTools/Pillow and the project's Sharp package.
No font software is embedded in the SVG: the two glyphs are outlined artwork.
"""
import hashlib
import json
import subprocess
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
REVIEW = ROOT / ".impeccable/review/favicon"
REVIEW.mkdir(parents=True, exist_ok=True)
font_path = ROOT / "node_modules/@fontsource-variable/figtree/files/figtree-latin-wght-normal.woff2"
font = instantiateVariableFont(TTFont(font_path), {"wght": 650}, inplace=True)
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
units = font["head"].unitsPerEm
tracking = -0.06 * units
positions = []
advance = 0
bounds = BoundsPen(glyphs)
for character in "ns":
    name = cmap[ord(character)]
    positions.append((name, advance))
    glyphs[name].draw(TransformPen(bounds, (1, 0, 0, 1, advance, 0)))
    advance += font["hmtx"].metrics[name][0] + tracking
xmin, ymin, xmax, ymax = bounds.bounds
scale = min(50 / (xmax - xmin), 40 / (ymax - ymin))
tx = 32 - (xmin + xmax) * scale / 2
ty = 32 + (ymin + ymax) * scale / 2
pen = SVGPathPen(glyphs, ntos=lambda value: f"{value:.3f}".rstrip("0").rstrip("."))
for name, offset in positions:
    glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, tx + offset * scale, ty)))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" data-monogram="ns">
  <title>Naren Srini</title>
  <rect width="64" height="64" rx="12" fill="#1757dc"/>
  <path fill="#fff" d="{pen.getCommands()}"/>
</svg>
'''
(PUBLIC / "favicon-ns.svg").write_text(svg)
(PUBLIC / "mark.svg").write_text(svg)
render = """import sharp from 'sharp';
const [source,publicDir,reviewDir]=process.argv.slice(1);
await sharp(source).resize(32,32).png().toFile(publicDir+'/favicon-ns-32.png');
await sharp(source).resize(180,180).flatten({background:'#1757dc'}).png().toFile(publicDir+'/apple-touch-icon-ns.png');
await sharp(source).resize(256,256).png().toFile(reviewDir+'/master-256.png');
"""
subprocess.run(["node", "--input-type=module", "-e", render, str(PUBLIC / "favicon-ns.svg"), str(PUBLIC), str(REVIEW)], cwd=ROOT, check=True)
with Image.open(REVIEW / "master-256.png") as master:
    master.save(PUBLIC / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    sheet = Image.new("RGB", (640, 240), "#f8fafc")
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 12), "Outlined Figtree 650 ns — asset previews, not browser chrome", fill="#142235")
    for row, background in enumerate(["#f8fafc", "#10151d"]):
        y = 44 + row * 92
        draw.rectangle((0, y, 639, y + 91), fill=background)
        ink = "#142235" if row == 0 else "#eef3fa"
        for column, size in enumerate([16, 32, 64]):
            x = 20 + column * 126
            icon = master.resize((size, size), Image.Resampling.LANCZOS)
            sheet.paste(icon, (x, y + 12), icon)
            draw.text((x + size + 8, y + 16), f"{size}px", fill=ink)
        zoom = master.resize((16, 16), Image.Resampling.LANCZOS).resize((80, 80), Image.Resampling.NEAREST)
        sheet.paste(zoom, (430, y + 6), zoom)
        draw.text((520, y + 32), "16px at 5x", fill=ink)
    sheet.save(REVIEW / "icon-preview.png")
assets = ["favicon-ns.svg", "favicon-ns-32.png", "favicon.ico", "apple-touch-icon-ns.png", "mark.svg"]
report = {
    "identity": "Original ns monogram artwork from the same self-hosted Figtree Variable face and 650 weight as the masthead",
    "colors": {"field": "#1757dc", "initials": "#ffffff"},
    "font_source": str(font_path.relative_to(ROOT)),
    "font_embedded": False,
    "cache_strategy": "New favicon-ns URLs; legacy mark.svg also updated",
    "files": {name: {"bytes": (PUBLIC / name).stat().st_size, "sha256": hashlib.sha256((PUBLIC / name).read_bytes()).hexdigest()} for name in assets},
    "preview": str(REVIEW / "icon-preview.png"),
}
(REVIEW / "provenance.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
