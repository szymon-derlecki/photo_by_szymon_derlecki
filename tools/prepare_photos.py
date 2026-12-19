"""Prepare photos for the website: resize, watermark, copyright EXIF, thumbnail.

Usage (from the project folder):
    python tools/prepare_photos.py <output_folder> <photo> [<photo> ...]

Example:
    python tools/prepare_photos.py images/aviation/airshows originals/aviation/*.JPG

For each photo it writes:
    <name>.jpg        max 1600 px wide, watermarked  (opened in the lightbox)
    <name>-thumb.jpg  3:2 centre crop, 900 px wide, watermarked (shown in the grid;
                      cropped here so the grid never cuts off the watermark)
<name> is the original file name, lower-case, with "_" replaced by "-".
Originals are never modified.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

TEXT = "\u00a9 Szymon Derlecki"
FONT = "C:/Windows/Fonts/segoeui.ttf"
MAX_FULL = 1600
MAX_THUMB = 900


def watermark(im):
    im = im.convert("RGBA")
    w, h = im.size
    font = ImageFont.truetype(FONT, int(w * 0.022))
    probe = ImageDraw.Draw(im)
    box = probe.textbbox((0, 0), TEXT, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    margin = int(w * 0.02)
    x, y = w - tw - margin - box[0], h - th - margin - box[1]

    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((x + 1, y + 1), TEXT, font=font, fill=(0, 0, 0, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(2))

    text = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(text).text((x, y), TEXT, font=font, fill=(255, 255, 255, 150))
    return Image.alpha_composite(Image.alpha_composite(im, shadow), text).convert("RGB")


def crop_3x2(im):
    """Centre crop to 3:2, the shape of the grid cells."""
    w, h = im.size
    if w / h > 1.5:
        nw = round(h * 1.5)
        return im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    nh = round(w / 1.5)
    return im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))


def exif():
    ex = Image.Exif()
    ex[0x013B] = "Szymon Derlecki"                              # Artist
    ex[0x8298] = "(c) Szymon Derlecki. All rights reserved."     # Copyright
    return ex


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    out_dir, files = sys.argv[1], sys.argv[2:]
    os.makedirs(out_dir, exist_ok=True)
    for path in files:
        name = os.path.splitext(os.path.basename(path))[0].lower().replace("_", "-")
        im = Image.open(path).convert("RGB")
        im.thumbnail((MAX_FULL, MAX_FULL), Image.LANCZOS)
        full = watermark(im)
        full.save(os.path.join(out_dir, name + ".jpg"),
                  quality=90, optimize=True, progressive=True, exif=exif())
        thumb = watermark(crop_3x2(im).resize(
            (MAX_THUMB, round(MAX_THUMB * 2 / 3)), Image.LANCZOS))
        thumb.save(os.path.join(out_dir, name + "-thumb.jpg"),
                   quality=85, optimize=True, progressive=True, exif=exif())
        print(f"{path} -> {out_dir}/{name}.jpg ({full.size[0]}x{full.size[1]})")


if __name__ == "__main__":
    main()
