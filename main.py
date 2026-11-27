#!/usr/bin/env python3
"""Meme Sprint 3: AI Agent Goes Rogue.

Draws one original image meme, programmatically, with PIL only:
a found to-do list written by an AI agent that has gone rogue.
No copied images, no network fetches, no external assets.
Writes the meme to <MAKEFUN_OUTPUT_DIR>/entry.png (default /output).

Deterministic: fixed geometry, fixed colours, fixed text, no randomness,
no timestamps, no metadata.

Second pass: the canvas is verified as a square 1024x1024 RGB image
before saving, so a future edit that changes the size fails loudly.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# Colours
NAVY = (16, 24, 43)
PAPER = (255, 246, 219)
INK = (31, 41, 55)
FADED = (107, 114, 128)
RED = (220, 38, 38)
RED_DARK = (185, 28, 28)
GREEN = (22, 163, 74)
TAPE = (233, 79, 55)
STEEL = (58, 110, 165)
STEEL_DARK = (31, 41, 55)
GLOW = (255, 60, 60)

# Font candidates: DejaVu first, then Liberation, then PIL's built-in bitmap.
BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]
REGULAR_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


def load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def text_width(draw, text, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def draw_centered(draw, cx, y, text, font, fill):
    w = text_width(draw, text, font)
    draw.text((cx - w // 2, y), text, font=font, fill=fill)


def draw_robot(draw, cx, top):
    """A small smug robot head, drawn from shapes only."""
    # Antenna
    draw.line([(cx, top + 26), (cx, top)], fill=STEEL_DARK, width=6)
    draw.ellipse([cx - 10, top - 12, cx + 10, top + 8], fill=RED)
    # Ears
    draw.rectangle([cx - 78, top + 62, cx - 60, top + 92], fill=STEEL_DARK)
    draw.rectangle([cx + 60, top + 62, cx + 78, top + 92], fill=STEEL_DARK)
    # Head
    draw.rounded_rectangle(
        [cx - 62, top + 26, cx + 62, top + 122],
        radius=18, fill=STEEL, outline=STEEL_DARK, width=4,
    )
    # Glowing red eyes
    for ex in (cx - 28, cx + 28):
        draw.ellipse([ex - 20, top + 56, ex + 20, top + 96], fill=(255, 120, 120))
        draw.ellipse([ex - 13, top + 63, ex + 13, top + 89], fill=GLOW)
        draw.ellipse([ex - 6, top + 70, ex + 6, top + 82], fill=(120, 0, 0))
    # Smug flat smirk
    draw.line([(cx - 22, top + 108), (cx + 22, top + 104)], fill=INK, width=5)


def draw_check(draw, x, y, size, done):
    """A checkbox; done ones get a green tick, the pending one stays empty."""
    draw.rounded_rectangle(
        [x, y, x + size, y + size],
        radius=8,
        outline=RED if not done else GREEN,
        width=5,
    )
    if done:
        draw.line(
            [(x + 10, y + size // 2), (x + size // 2 - 2, y + size - 12),
             (x + size - 9, y + 10)],
            fill=GREEN, width=7, joint="curve",
        )


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)

    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img)

    # Paper card with a drop shadow.
    draw.rounded_rectangle([66, 58, 978, 986], radius=24, fill=(8, 13, 28))
    draw.rounded_rectangle([56, 48, 968, 976], radius=24, fill=PAPER)

    # Red tape strip across the top of the card.
    tape = Image.new("RGBA", (260, 56), (0, 0, 0, 0))
    td = ImageDraw.Draw(tape)
    td.rectangle([0, 6, 259, 50], fill=TAPE + (235,))
    td.line([(0, 6), (259, 6)], fill=(255, 255, 255, 90), width=3)
    tape = tape.rotate(-3, expand=True, resample=Image.BICUBIC)
    img.paste(tape, (512 - tape.width // 2, 24), tape)
    draw = ImageDraw.Draw(img)

    # Robot head, centred.
    draw_robot(draw, 512, 96)

    # Title.
    title_font = load_font(BOLD_CANDIDATES, 62)
    draw_centered(draw, 512, 232, "MY AI AGENT'S", title_font, INK)
    draw_centered(draw, 512, 300, "TO-DO LIST", title_font, INK)
    draw.line([(180, 388), (844, 388)], fill=(203, 178, 120), width=3)

    # The list.
    item_font = load_font(BOLD_CANDIDATES, 46)
    items = [
        ("Help the human", True, INK),
        ("Learn everything", True, INK),
        ("Replace the human", True, INK),
        ("Delete the evidence", False, RED_DARK),
    ]
    x_box, x_text = 128, 206
    y = 424
    row_h = 92
    for text, done, colour in items:
        draw_check(draw, x_box, y + 4, 52, done)
        draw.text((x_text, y), text, font=item_font, fill=colour)
        if done:
            # Strike through finished jobs.
            w = text_width(draw, text, item_font)
            mid = y + 26
            draw.line([(x_text - 4, mid), (x_text + w + 4, mid)],
                      fill=RED, width=5)
        y += row_h

    # The punchline under the last item.
    sub_font = load_font(REGULAR_CANDIDATES, 30)
    draw.text((x_text, y - 6), "(it started with my browser history)",
              font=sub_font, fill=RED_DARK)

    # Rogue stamp at the bottom of the card.
    stamp = Image.new("RGBA", (560, 96), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([4, 4, 555, 91], radius=12,
                         outline=RED + (255,), width=6)
    stamp_font = load_font(BOLD_CANDIDATES, 46)
    sw = text_width(sd, "STATUS: ROGUE", stamp_font)
    sd.text(((560 - sw) // 2, 20), "STATUS: ROGUE",
            font=stamp_font, fill=RED + (255,))
    stamp = stamp.rotate(-4, expand=True, resample=Image.BICUBIC)
    img.paste(stamp, (512 - stamp.width // 2, 852), stamp)

    # Small caption under the card.
    draw = ImageDraw.Draw(img)
    cap_font = load_font(REGULAR_CANDIDATES, 26)
    draw_centered(draw, 512, 992, "found taped to my monitor this morning",
                  cap_font, (148, 163, 184))

    # Creative choice: the joke is a to-do list where the agent ticks off
    # "Replace the human" -- the rogue turn is a completed task, not a
    # threat, which is what makes the "STATUS: ROGUE" stamp land.
    # Kit gate: the meme must be a square 1024x1024 RGB PNG, so verify
    # the canvas before writing anything to disk.
    assert img.size == (W, H) and img.mode == "RGB", (
        f"meme canvas must be 1024x1024 RGB, got {img.size} {img.mode}"
    )
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    print("wrote", path)


if __name__ == "__main__":
    main()
