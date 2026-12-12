"""Regenerate packaging/app.ico (a simple geometric app icon) with Pillow.

The icon is committed, so builds do not need Pillow. Run only to change it:
    python packaging/make_icon.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

SIZE = 256
OUT = Path(__file__).with_name("app.ico")


def draw() -> Image.Image:
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Rounded tile.
    d.rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), radius=48, fill=(24, 63, 99, 255))
    # Timeline: a horizontal line with three scan markers.
    y = 178
    d.line((44, y, 212, y), fill=(160, 196, 224, 255), width=10)
    for x in (64, 128, 192):
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(160, 196, 224, 255))
    # Check mark above the timeline.
    d.line([(78, 98), (114, 134), (182, 62)], fill=(255, 255, 255, 255), width=24, joint="curve")
    return img


if __name__ == "__main__":
    draw().save(OUT, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print(f"wrote {OUT}")
