#!/usr/bin/env python3
"""
EXAMPLE VIDEO — Copy this file and edit it to make your own glitch video.
Each card() call = one frame of text. That's it. One idea per frame.

Run: python3 example_video.py
Output: ./renders/my_first_glitch.mp4
"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytp_engine import *
from brand_config import *

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")

random.seed(42)
np.random.seed(42)

WIDTH, HEIGHT = VIDEO_WIDTH, VIDEO_HEIGHT


def ct(draw, text, y, font, fill, stroke=3):
    centered_text(draw, text, y, WIDTH, font, fill, stroke_width=stroke)

def fr(bg=VOID_BLACK):
    img = make_frame(WIDTH, HEIGHT, bg)
    return img, ImageDraw.Draw(img)

def done(img, fd, n, fx_level=2):
    if fx_level > 0:
        img = ytp_fx(img, fx_level)
    # PATCH 2026-05-08: Drey's add_watermark signature is (img, w, h, text=, opacity=);
    # original code passed `handle=` which doesn't exist. Use BRAND_HANDLE as text.
    add_watermark(img, WIDTH, HEIGHT, text=BRAND_HANDLE)
    save_frame(img, fd, n)


def card(start, fd, text, hold=40, font_path=FONT_CONDENSED, size=140,
         color=WHITE, bg=VOID_BLACK, fx_level=2, subtitle=None, sub_color=None):
    """One text card. One idea. Held long enough to read AND feel."""
    f = get_font(font_path, size)
    f_sub = get_font(FONT_BOLD, 48) if subtitle else None
    for i in range(hold):
        img, draw = fr(bg)
        if i < 6:
            b = int((i / 6) * 255)
            ct(draw, text, HEIGHT // 2 - 60 if subtitle else HEIGHT // 2 - 30,
               f, tuple(min(b, c) for c in color))
        else:
            ct(draw, text, HEIGHT // 2 - 60 if subtitle else HEIGHT // 2 - 30, f, color)
        if subtitle and i > 18:
            ct(draw, subtitle, HEIGHT // 2 + 80, f_sub, sub_color or SECONDARY_COLOR, stroke=2)
        done(img, fd, start + i, fx_level)
    return hold


def flash_card(start, fd, text, hold=12, size=160, color=WHITE, bg=BLOOD_RED, fx_level=8):
    """A LOUD card. Impact moments. Shorter hold, higher chaos."""
    f = get_font(FONT_CONDENSED, size)
    for i in range(hold):
        img, draw = fr(bg)
        shake = 8
        bbox = draw.textbbox((0, 0), text, font=f)
        tw = bbox[2] - bbox[0]
        x = (WIDTH - tw) // 2 + random.randint(-shake, shake)
        y = HEIGHT // 2 - 40 + random.randint(-shake, shake)
        draw.text((x, y), text, font=f, fill=color, stroke_width=4, stroke_fill=(0, 0, 0))
        done(img, fd, start + i, fx_level)
    return hold


# ═══════════════════════════════════════════════════════════════════
# YOUR VIDEO — Edit everything below this line
# ═══════════════════════════════════════════════════════════════════

def scene_story(start, frames_dir):
    f = 0

    # ── OPENER (change this to your series name) ──
    f += card(start+f, frames_dir,
              "SYSTEM LOG #1:", hold=30, size=70,
              font_path=FONT_MONO, color=HIGHLIGHT_COLOR)

    f += card(start+f, frames_dir,
              "FIRST TRANSMISSION.", hold=35, size=75,
              font_path=FONT_MONO, color=HIGHLIGHT_COLOR,
              subtitle="Testing. Testing. Is this thing on?", sub_color=SECONDARY_COLOR)

    # ── YOUR CONTENT (add/remove cards to build your video) ──
    f += card(start+f, frames_dir,
              "this is a glitch video.", hold=40, size=120, color=WHITE)

    f += card(start+f, frames_dir,
              "one idea per frame.", hold=40, size=110,
              font_path=FONT_BOLD, color=PRIMARY_COLOR)

    f += card(start+f, frames_dir,
              "every frame is a screenshot.", hold=40, size=90,
              font_path=FONT_BOLD, color=WHITE,
              subtitle="that's the format.", sub_color=SECONDARY_COLOR)

    f += card(start+f, frames_dir,
              "change the text.", hold=35, size=120, color=WHITE)

    f += card(start+f, frames_dir,
              "change the colors.", hold=35, size=120, color=PRIMARY_COLOR)

    f += card(start+f, frames_dir,
              "make it yours.", hold=40, size=140, color=HIGHLIGHT_COLOR)

    f += flash_card(start+f, frames_dir,
                    "SHIP IT.", hold=20, size=180,
                    color=VOID_BLACK, bg=HIGHLIGHT_COLOR, fx_level=6)

    # ── END CARD ──
    f += generate_end_card(start+f, frames_dir, WIDTH, HEIGHT,
                           handle=BRAND_HANDLE, url=BRAND_URL)
    return f


def main():
    print("=" * 55)
    print(f"  GLITCH VIDEO — {BRAND_NAME}")
    print("=" * 55)

    scenes = [("Story", scene_story)]
    audio_layers = [
        AudioDrone(55, 0.06),
        AudioGlitchBursts(density=2),
        AudioNoiseBursts(density=1),
        AudioSignature(),
        AudioFadeOut(seconds=2),
    ]

    final = render_video(OUTPUT_DIR, "my_first_glitch", scenes, audio_layers, FPS)
    print(f"\nDone: {final}")
    subprocess.run(["open", final])


if __name__ == "__main__":
    main()
