#!/usr/bin/env python3
"""Trace the V03 logo PNGs into SVG.

The designer delivered the V03 logos as PNG only (12827 px / 4552 px wide,
ink on transparent). Their shapes are flat single-colour forms, so tracing
the full-resolution files with potrace gives a vector that matches them at
any size.

Writes
  content/logo-V03/svg/<same name>.svg   archive copies: original canvas and
                                         padding, original colour (black/white)
  assets/img/logo.svg                    site: word mark, cropped to the ink,
  assets/img/cc-icon.svg                 site: CC icon, cropped to the ink;
                                         both fill="currentColor" so the page
                                         colours them (via <use> or as a mask)
  assets/img/favicon.svg                 site: icon on Warm Ivory

Needs: macOS `sips`, `potrace` (brew install potrace), numpy.
Run:   cd tools && python3 trace_logos.py
"""
import re
import struct
import subprocess
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "logo-V03"
ARCHIVE = SRC / "svg"
IMG = ROOT / "assets" / "img"

# Favicon colours = palette primitives in styles/tokens.css (Warm Ivory,
# Deep Charcoal). An SVG file cannot read CSS custom properties.
FAV_BG, FAV_FG = "#F3EFE8", "#292D2B"

POTRACE = ["potrace", "--svg", "--turdsize", "4", "--alphamax", "1.0",
           "--opttolerance", "0.2"]


def load_rgba(png: Path, tmp: Path) -> np.ndarray:
    bmp = tmp / (png.stem + ".bmp")
    subprocess.run(["sips", "-s", "format", "bmp", str(png), "--out", str(bmp)],
                   check=True, capture_output=True)
    d = bmp.read_bytes()
    off = struct.unpack_from("<I", d, 10)[0]
    w, h = struct.unpack_from("<ii", d, 18)
    bpp = struct.unpack_from("<H", d, 28)[0]
    assert bpp == 32, f"{png.name}: expected RGBA, got {bpp} bpp"
    a = np.frombuffer(d, np.uint8, count=w * 4 * abs(h), offset=off)
    a = a.reshape(abs(h), w, 4)
    return a if h < 0 else a[::-1]


def trace(png: Path, white: bool, tmp: Path):
    """Return (paths, width, height, bbox) in potrace's coordinate space."""
    a = load_rgba(png, tmp).astype(float) / 255
    alpha, lum = a[..., 3], a[..., :3].mean(-1)
    ink = alpha * (lum if white else 1 - lum)
    bw = ink > 0.5
    ys, xs = np.nonzero(bw)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    pbm = tmp / (png.stem + ".pbm")
    pbm.write_bytes(b"P4\n%d %d\n" % (bw.shape[1], bw.shape[0])
                    + np.packbits(bw, axis=1).tobytes())
    out = subprocess.run(POTRACE + ["-o", "-", str(pbm)], check=True,
                         capture_output=True, text=True).stdout
    paths = re.findall(r"<path d=\"[^\"]+\"/>", out)
    assert paths, f"{png.name}: potrace returned no paths"
    paths = [re.sub(r"\s+", " ", p) for p in paths]
    return paths, bw.shape[1], bw.shape[0], bbox


def svg(view, transform, paths, fill, extra="", symbol_id=None, label=None):
    x, y, w, h = view
    idattr = f' id="{symbol_id}"' if symbol_id else ""
    title = f"<title>{label}</title>" if label else ""
    role = ' role="img"' if label else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}"'
            f'{role}>{title}{extra}'
            f'<g{idattr} fill="{fill}" transform="{transform}">'
            + "".join(paths) + "</g></svg>\n")


def main():
    ARCHIVE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        traced = {}
        for png in sorted(SRC.glob("*.png")):
            white = "wei" in png.stem.lower()
            paths, W, H, bbox = trace(png, white, tmp)
            traced[png.stem] = (paths, W, H, bbox)
            # Archive: full original canvas, original colour.
            tr = f"translate(0,{H}) scale(0.1,-0.1)"
            (ARCHIVE / (png.stem + ".svg")).write_text(svg(
                (0, 0, W, H), tr, paths, "#FFFFFF" if white else "#000000",
                label="CC Coaching &amp; Consulting"))
            print(f"{png.name}: {len(paths)} paths, ink bbox {bbox}")

        pad = 4
        for stem, out, sid in [("CC_Logo_v03_Schwarz", "logo.svg", "logo"),
                               ("CC_Logo_v03_Icon_schwarz", "cc-icon.svg", "cc-icon")]:
            paths, W, H, (x0, y0, x1, y1) = traced[stem]
            view = (0, 0, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad)
            tr = f"translate({pad - x0},{H - y0 + pad}) scale(0.1,-0.1)"
            (IMG / out).write_text(svg(view, tr, paths, "currentColor",
                                       symbol_id=sid,
                                       label="CC Coaching &amp; Consulting"))
            print(f"assets/img/{out}: {view[2]} x {view[3]}")

        # Favicon: icon centred on a square of Warm Ivory, 72 % wide.
        paths, W, H, (x0, y0, x1, y1) = traced["CC_Logo_v03_Icon_schwarz"]
        iw, ih = x1 - x0, y1 - y0
        side = round(iw / 0.72)
        ox, oy = (side - iw) / 2, (side - ih) / 2
        tr = f"translate({ox - x0:.1f},{H - y0 + oy:.1f}) scale(0.1,-0.1)"
        bg = f'<rect width="{side}" height="{side}" fill="{FAV_BG}"/>'
        (IMG / "favicon.svg").write_text(
            svg((0, 0, side, side), tr, paths, FAV_FG, extra=bg))
        print(f"assets/img/favicon.svg: {side} x {side}")


if __name__ == "__main__":
    main()
