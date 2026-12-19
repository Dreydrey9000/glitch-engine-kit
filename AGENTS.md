# glitch-engine-kit

Python toolkit for generating card-based glitch-style videos from text using Pillow, NumPy, and `ffmpeg`.

## Key Files

- `brand_config.py` — brand settings (`BRAND_NAME`, `BRAND_HANDLE`, `BRAND_URL`, colors, `VIDEO_WIDTH`, `VIDEO_HEIGHT`, `FPS`)
- `example_video.py` — template script to copy and customize (`card()`, `flash_card()`, `scene_story()`)
- `ytp_engine.py` — core rendering and glitch effects engine (avoid editing unless changing engine behavior)
- `README.md` — setup, building blocks, parameters, and usage tips

## Commands

- Install dependencies: `brew install ffmpeg` and `pip3 install pillow numpy`
- Render example video: `python3 example_video.py` (outputs to `./renders/` and auto-opens)
- Custom video: copy `example_video.py` to a new file and run `python3 <your_script>.py`
- Build / test: no build step or automated test suite is present in this repo.

## Requirements

- macOS (uses system fonts: DIN Condensed Bold, Arial Bold, Menlo)
- Python 3.10+
- `ffmpeg`, `pillow`, and `numpy`

## Safety Boundaries

- Copy `example_video.py` instead of overwriting the template when creating one-off videos.
- Do not commit rendered video artifacts under `renders/`.
- Check downstream compatibility before changing `ytp_engine.py` or `brand_config.py` constants.

## Workspace / ICM

File lookup: run `wheres <words>` before asking where files live. Workspace map: `~/drey-hq/AGENTS.md`.
