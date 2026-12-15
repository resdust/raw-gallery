"""Local RAW contact sheets, scene grades and paired gallery exports."""

import argparse
import shutil
from pathlib import Path

import piexif
import rawpy
from develop import develop, preview
from PIL import Image, ImageCms, ImageDraw, ImageFont

ICC = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
MODES = "sea surf sky mist wood bloom food hall amber night mono".split()


def metadata(path):
    with path.open("rb") as f:
        try:
            data = piexif.load(f.read(1024 * 1024))
        except Exception:
            return "", "", "", 0
    d = data.get("Exif") or {}

    def decode(v):
        return v.decode(errors="replace").strip() if isinstance(v, bytes) else ""

    def number(key):
        pair = d.get(key)
        return pair[0] / pair[1] if pair and pair[1] else 0

    model = decode(data["0th"].get(272))
    if model == "ILCE-7CR":
        model = "Sony α7CR"
    lens = decode(d.get(42036))
    date = decode(d.get(36867))[:10].replace(":", "  /  ")
    mm, ap, ss = map(number, (37386, 33437, 33434))
    iso = d.get(34855) or 0
    settings = [
        f"{mm:g} mm" if mm else "",
        f"f/{ap:g}" if ap else "",
        f"{d[33434][0]}/{d[33434][1]} s" if ss else "",
        f"ISO {iso}" if iso else "",
    ]
    return (
        "   /   ".join(filter(None, (model, lens))),
        date,
        "    ·    ".join(filter(None, settings)),
        iso,
    )


def frame(im, title, english, meta, font_path):
    w, h = im.size
    k = w / 1326 * (1.17 if h > w else 1)
    m = round(w * 0.043)
    y = m + h
    mat = Image.new("RGB", (w + 2 * m, y + round(150 * k)), (251, 249, 247))
    mat.paste(im, (m, m))
    dr = ImageDraw.Draw(mat)

    def font(size, role):
        mac = Path("/System/Library/Fonts")
        file, index = {
            "title": ("Supplemental/Songti.ttc", 6),
            "italic": ("Supplemental/Baskerville.ttc", 2),
            "body": ("Avenir Next.ttc", 7),
        }[role]
        options = [
            (mac / file, index),
            ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 2),
            ("C:/Windows/Fonts/msyh.ttc", 0),
            ("DejaVuSans.ttf", 0),
        ]
        if font_path:
            options.insert(0, (font_path, 0))
        for f, i in options:
            try:
                return ImageFont.truetype(str(f), max(8, round(size * k)), index=i)
            except (OSError, ValueError):
                continue
        return ImageFont.load_default(size=max(8, round(size * k)))

    cam, date, params, _ = meta
    for pct in range(100, 39, -5):
        t = pct / 100
        cn, it, reg = (
            font(37 * t, "title"),
            font(27 * t, "italic"),
            font(19 * t, "body"),
        )
        span = cn.getlength(title) + (
            72 * k * t + it.getlength(english) if english else 0
        )
        if (
            max(span + reg.getlength(cam), reg.getlength(date) + reg.getlength(params))
            < w * 0.97
        ):
            break
    else:
        raise ValueError("Shorten the caption")
    if any(
        ord(c) > 0x2FFF and bytes(cn.getmask(c)) == bytes(cn.getmask(chr(0x10FFFF)))
        for c in title
    ):
        raise ValueError("Supply --font with CJK support")
    by = y + round(65 * k)
    dr.text((m, by), title, "#292524", font=cn, anchor="ls")
    if english:
        x = m + cn.getlength(title)
        u = k * t
        dr.line(
            (x + 16 * u, by - 10 * u, x + 54 * u, by - 10 * u),
            "#99896f",
            width=max(1, round(k)),
        )
        dr.text((x + 72 * u, by), english, "#514c48", font=it, anchor="ls")
    dr.text((m + w, by), cam, "#272421", font=reg, anchor="rs")
    by = y + round(104 * k)
    dr.text((m, by), date, "#5b5855", font=reg, anchor="ls")
    dr.text((m + w, by), params, "#5b5855", font=reg, anchor="rs")
    return mat


def save(im, path, quality=97):
    # Only pixel data and the output profile are forwarded.
    im.info.clear()
    im.save(path, quality=quality, subsampling=0, dpi=(300, 300), icc_profile=ICC)
    with Image.open(path) as check:
        check.load()
        if check.size != im.size or check.getexif():
            raise ValueError(path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path, help="New local directory")
    p.add_argument("--mode", choices=MODES, default="hall")
    p.add_argument("--sheet", action="store_true")
    p.add_argument("--title")
    p.add_argument("--english", default="")
    p.add_argument("--font", type=Path)
    p.add_argument("--ev", type=float, default=-0.35)
    p.add_argument("--angle", type=float, default=0)
    p.add_argument("--crop", type=float, nargs=4, default=[0, 0, 100, 100])
    p.add_argument("--focus", type=float, nargs=2, default=[50, 50])
    args = p.parse_args()
    src = args.source.resolve(strict=True)
    out = args.out.resolve()
    paths = sorted(
        f
        for f in (src.iterdir() if src.is_dir() else [src])
        if f.is_file() and f.suffix.lower() == ".arw"
    )
    if not paths or len({f.stem.casefold() for f in paths}) != len(paths):
        p.error("Need ARW files with distinct names")
    if len(paths) > 1 and (args.title or args.english):
        p.error("Use per-photo captions with one input")
    if out.is_relative_to(src if src.is_dir() else src.parent):
        p.error("Choose a separate destination outside the source folder")
    if (
        not -3 <= args.ev <= 3
        or not -6 <= args.angle <= 6
        or not all(0 <= i <= 100 for i in args.crop + args.focus)
    ):
        p.error("Use EV ±3, angle ±6 and 0–100 coordinates")
    out.mkdir(parents=True, exist_ok=False)
    for folder in (
        ["originals"] if args.sheet else ["originals", "Photos", "Framed", "Pairs"]
    ):
        (out / folder).mkdir()
    for j, f in enumerate(paths):
        path = out / "originals" / f.name
        shutil.copyfile(f, path)
        if path.stat().st_size != f.stat().st_size:
            raise IOError(f)
        if args.sheet:
            if j % 20 == 0:
                sheet = Image.new("RGB", (1600, 1500), "#222222")
            with rawpy.imread(str(path)) as raw:
                img = preview(raw)
            img.thumbnail((392, 265))
            x = j % 4 * 400
            y = j % 20 // 4 * 300
            sheet.paste(img, (x + (400 - img.width) // 2, y))
            ImageDraw.Draw(sheet).text(
                (x + 12, y + 268), f.name, font=ImageFont.load_default(size=18)
            )
            if j % 20 == 19 or j == len(paths) - 1:
                save(sheet, out / f"sheet-{j // 20 + 1:03}.jpg", 90)
            continue
        meta = metadata(path)
        before, im = develop(
            path, args.mode, args.angle, *args.focus, args.crop, args.ev, meta[-1]
        )
        mat = frame(im, args.title or f.stem, args.english, meta, args.font)
        name = f.stem + ".jpg"
        save(im, out / "Photos" / name)
        save(mat, out / "Framed" / name)
        w, h = before.size
        pair = Image.new("RGB", (2 * w + 8, h), "#faf8f5")
        pair.paste(before, (0, 0))
        pair.paste(im.resize((w, h), Image.Resampling.LANCZOS), (w + 8, 0))
        save(pair, out / "Pairs" / name, 92)
        print(name, flush=True)


if __name__ == "__main__":
    main()
