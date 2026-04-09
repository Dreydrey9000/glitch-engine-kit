# Glitch Engine Kit

Make glitch-style videos from text. No video editing software needed. Just Python.

Built by [@itisdrey](https://instagram.com/itisdrey) — the same engine behind the 30-episode Glitch Video Series.

## What This Makes

Card-based glitch videos where every frame is one idea, one punchline, one screenshot. Meme pacing with VHS effects, chromatic aberration, scan lines, and bass-hit audio.

## Setup (5 minutes)

### Requirements
- macOS (uses system fonts — DIN Condensed Bold, Arial Bold, Menlo)
- Python 3.10+
- ffmpeg

### Install

```bash
# Install ffmpeg if you don't have it
brew install ffmpeg

# Install Python dependencies
pip3 install pillow numpy
```

That's it.

## How to Use

### Step 1: Edit `brand_config.py`
Change your name, handle, colors, and video size. This file controls the look of every video you make.

### Step 2: Copy `example_video.py` and edit it
Each `card()` = one frame of text. Each `flash_card()` = a loud impact frame. Add, remove, or change them.

### Step 3: Run it

```bash
python3 example_video.py
```

Video renders to `./renders/` and auto-opens.

## The Building Blocks

| Function | What It Does |
|----------|-------------|
| `card()` | One line of text, centered, held for N frames. Fades in. |
| `flash_card()` | Impact moment — shakes, bright background, high glitch. |
| `promo_card()` | Client shoutout — name + handle + detail. |
| `generate_end_card()` | Your handle + URL end card. |

### card() Parameters

```python
card(start, frames_dir,
    "YOUR TEXT HERE",      # The text
    hold=40,               # How long it stays (30fps, so 40 = 1.3 seconds)
    size=140,              # Font size
    color=WHITE,           # Text color (RGB tuple)
    font_path=FONT_CONDENSED,  # Font (FONT_CONDENSED, FONT_BOLD, FONT_MONO)
    subtitle="optional",   # Smaller text below
    sub_color=MAGENTA,     # Subtitle color
    fx_level=2             # Glitch intensity (0=none, 2=subtle, 8=chaos)
)
```

### Colors Available

```python
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
NEON_GREEN = (57, 255, 20)
BLOOD_RED = (200, 0, 0)
YELLOW = (255, 255, 0)
HOT_PINK = (255, 20, 147)
ORANGE = (255, 140, 0)
```

Or use any RGB tuple: `(R, G, B)`

## Making Your Own Videos

1. Copy `example_video.py` to a new file (e.g., `my_hot_take.py`)
2. Edit the cards inside `scene_story()`
3. Run it: `python3 my_hot_take.py`
4. Each video renders in 1-3 minutes

## Tips

- **One idea per frame.** If you need a comma, it's two frames.
- **Hold longer on punchlines** (45-50 frames). Shorter on setup (30-35).
- **flash_card() for impact.** Use sparingly — 2-3 per video max.
- **Subtitles for callbacks.** Main text = the setup, subtitle = the punchline.
- **fx_level=2 is default.** Bump to 6-8 for chaos moments, keep at 2 for readable frames.

## File Structure

```
glitch-engine-kit/
├── README.md           ← You're here
├── brand_config.py     ← YOUR brand settings (edit this first)
├── example_video.py    ← Template to copy and customize
├── ytp_engine.py       ← The engine (don't edit unless you know what you're doing)
└── renders/            ← Your videos render here
```

## Credits

Engine by [@itisdrey](https://instagram.com/itisdrey). Part of the Glitch Video Series.

If you make something with this, tag @itisdrey. Or don't. The AI will know either way.
