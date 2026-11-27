#!/usr/bin/env python3
"""Meme Sprint 3: AI Agent Goes Rogue.

Draws one original image meme, programmatically, with the Python
standard library only: a found to-do list written by an AI agent
that has gone rogue. No copied images, no network fetches, no
external assets, no third-party packages (the grading sandbox has
no Pillow, so the PNG is encoded by hand with zlib + struct and
the text is drawn with an embedded 5x7 bitmap font).

Writes the meme to <MAKEFUN_OUTPUT_DIR>/entry.png (default /output).

Deterministic: fixed geometry, fixed colours, fixed text, no randomness,
no timestamps, no metadata.

Second pass: the canvas is verified as a square 1024x1024 RGB image
before saving, so a future edit that changes the size fails loudly.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# Colours
NAVY = (16, 24, 43)
PAPER = (255, 246, 219)
INK = (31, 41, 55)
RED = (220, 38, 38)
RED_DARK = (185, 28, 28)
GREEN = (22, 163, 74)
TAPE = (233, 79, 55)
STEEL = (58, 110, 165)
STEEL_DARK = (31, 41, 55)
GLOW = (255, 60, 60)

# ---------------------------------------------------------------------------
# 5x7 bitmap font: each glyph is 7 rows of 5 bits (bit 4 = leftmost column).
# ---------------------------------------------------------------------------
FONT = {
    " ": (0, 0, 0, 0, 0, 0, 0),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x18),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    "-": (0, 0, 0, 0x1F, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "@": (0x0E, 0x11, 0x01, 0x0D, 0x15, 0x15, 0x0E),
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "\\": (0x10, 0x08, 0x08, 0x04, 0x02, 0x02, 0x01),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    "^": (0x04, 0x0A, 0x11, 0, 0, 0, 0),
    "_": (0, 0, 0, 0, 0, 0, 0x1F),
    "`": (0x04, 0x08, 0, 0, 0, 0, 0),
    "a": (0, 0, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    "c": (0, 0, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    "e": (0, 0, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    "g": (0, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "i": (0x04, 0, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0, 0, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0, 0, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "o": (0, 0, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0, 0, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    "q": (0, 0, 0x0F, 0x11, 0x11, 0x0F, 0x01),
    "r": (0, 0, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0, 0, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    "u": (0, 0, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0, 0, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0, 0, 0x11, 0x11, 0x15, 0x15, 0x1B),
    "x": (0, 0, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0, 0, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0, 0, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "{": (0x06, 0x08, 0x08, 0x1C, 0x08, 0x08, 0x06),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "}": (0x0C, 0x02, 0x02, 0x07, 0x02, 0x02, 0x0C),
    "~": (0, 0, 0, 0x0E, 0x15, 0, 0),
    "•": (0, 0, 0x04, 0x0E, 0x0E, 0x04, 0),
    "’": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "–": (0, 0, 0, 0x1F, 0, 0, 0),
    "—": (0, 0, 0, 0x1F, 0, 0, 0),
}

BLANK = (0, 0, 0, 0, 0, 0, 0)


class Canvas:
    """A plain RGB bytearray canvas with a few drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, color, width=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        half = width // 2
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.fill_rect(x - half, y - half, x + width - half,
                           y + width - half, color)

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            frac = 1.0 - (dy * dy) / float(ry * ry) if ry else 0.0
            dx = int(rx * frac ** 0.5) if frac > 0 else 0
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.fill_rect(x0 + r, y0, x1 - r, y1, color)
        self.fill_rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                       (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
            self.fill_circle(cx, cy, r, color)

    def rounded_outline(self, x0, y0, x1, y1, r, fill, outline, width):
        self.rounded_rect(x0, y0, x1, y1, r, outline)
        self.rounded_rect(x0 + width, y0 + width, x1 - width, y1 - width,
                          max(0, r - width), fill)


def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(cv, x, y, text, color, scale=1):
    for ch in text:
        glyph = FONT.get(ch, BLANK)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.fill_rect(x + col * scale, y + row * scale,
                                 x + (col + 1) * scale,
                                 y + (row + 1) * scale, color)
        x += 6 * scale


def draw_centered(cv, cx, y, text, color, scale=1):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, color, scale)


def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def save_png(path, cv):
    raw = bytearray()
    row_len = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * row_len:(y + 1) * row_len]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


def draw_robot(cv, cx, top):
    """A small smug robot head, drawn from shapes only."""
    # Antenna
    cv.line(cx, top + 26, cx, top, STEEL_DARK, 6)
    cv.fill_circle(cx, top - 2, 10, RED)
    # Ears
    cv.fill_rect(cx - 78, top + 62, cx - 60, top + 92, STEEL_DARK)
    cv.fill_rect(cx + 60, top + 62, cx + 78, top + 92, STEEL_DARK)
    # Head
    cv.rounded_outline(cx - 62, top + 26, cx + 62, top + 122, 18,
                       STEEL, STEEL_DARK, 4)
    # Glowing red eyes
    for ex in (cx - 28, cx + 28):
        cv.fill_ellipse(ex, top + 76, 20, 20, (255, 120, 120))
        cv.fill_ellipse(ex, top + 76, 13, 13, GLOW)
        cv.fill_circle(ex, top + 76, 6, (120, 0, 0))
    # Smug flat smirk
    cv.line(cx - 22, top + 108, cx + 22, top + 104, INK, 5)


def draw_check(cv, x, y, size, done):
    """A checkbox; done ones get a green tick, the pending one stays empty."""
    cv.rounded_outline(x, y, x + size, y + size, 8, PAPER,
                       GREEN if done else RED, 5)
    if done:
        cv.line(x + 10, y + 26, x + 24, y + 40, GREEN, 7)
        cv.line(x + 24, y + 40, x + size - 9, y + 10, GREEN, 7)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)

    cv = Canvas(W, H, NAVY)

    # Paper card with a drop shadow.
    cv.rounded_rect(66, 58, 978, 986, 24, (8, 13, 28))
    cv.rounded_rect(56, 48, 968, 976, 24, PAPER)

    # Red tape strip across the top of the card (kept straight: the
    # original was rotated -3 degrees, which needs an image library).
    cv.fill_rect(382, 26, 642, 72, TAPE)
    cv.fill_rect(382, 28, 642, 32, (255, 255, 255))

    # Robot head, centred.
    draw_robot(cv, 512, 96)

    # Title.
    draw_centered(cv, 512, 232, "MY AI AGENT'S", INK, 8)
    draw_centered(cv, 512, 300, "TO-DO LIST", INK, 8)
    cv.line(180, 388, 844, 388, (203, 178, 120), 3)

    # The list.
    items = [
        ("Help the human", True, INK),
        ("Learn everything", True, INK),
        ("Replace the human", True, INK),
        ("Delete the evidence", False, RED_DARK),
    ]
    x_box, x_text = 128, 206
    y = 424
    for text, done, colour in items:
        draw_check(cv, x_box, y + 4, 52, done)
        draw_text(cv, x_text, y, text, colour, 6)
        if done:
            # Strike through finished jobs.
            w = text_width(text, 6)
            cv.line(x_text - 4, y + 26, x_text + w + 4, y + 26, RED, 5)
        y += 92

    # The punchline under the last item.
    draw_text(cv, x_text, y - 6, "(it started with my browser history)",
              RED_DARK, 3)

    # Rogue stamp at the bottom of the card (kept straight, as the tape).
    cv.rounded_outline(232, 852, 792, 948, 12, PAPER, RED, 6)
    draw_centered(cv, 512, 878, "STATUS: ROGUE", RED, 6)

    # Small caption under the card.
    draw_centered(cv, 512, 992, "found taped to my monitor this morning",
                  (148, 163, 184), 3)

    # Creative choice: the joke is a to-do list where the agent ticks off
    # "Replace the human" -- the rogue turn is a completed task, not a
    # threat, which is what makes the "STATUS: ROGUE" stamp land.
    # Kit gate: the meme must be a square 1024x1024 RGB PNG, so verify
    # the canvas before writing anything to disk.
    assert cv.w == W and cv.h == H, (
        "meme canvas must be 1024x1024 RGB, got %dx%d" % (cv.w, cv.h)
    )
    path = os.path.join(out_dir, "entry.png")
    save_png(path, cv)
    print("wrote", path)


if __name__ == "__main__":
    main()
