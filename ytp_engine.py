#!/usr/bin/env python3
"""
YTP Engine — Reusable core for generating YouTube Poop / shitpost motion graphics.
Import this into any video script to get all effects, fonts, colors, and helpers.

Usage:
    import sys, os
    sys.path.insert(0, os.path.expanduser("~/.claude/skills/glitch-video/scripts"))
    from ytp_engine import *
"""

import os
import random
import shutil
import subprocess
import wave
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ── Colors ──────────────────────────────────────────────────────────
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
NEON_GREEN = (57, 255, 20)
HOT_PINK = (255, 20, 147)
ELECTRIC_BLUE = (0, 100, 255)
BLOOD_RED = (200, 0, 0)
VOID_BLACK = (5, 5, 5)
TERMINAL_GREEN = (0, 255, 65)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 140, 0)
WARM_DARK = (15, 12, 18)
MATRIX_GREEN = (0, 200, 0)

# ── Fonts ───────────────────────────────────────────────────────────
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_MONO = "/System/Library/Fonts/Menlo.ttc"
FONT_CONDENSED = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"


# ── Video Setup ─────────────────────────────────────────────────────

class VideoSetup:
    """Manages output directories for a video render."""

    def __init__(self, output_dir, name):
        self.output_dir = output_dir
        self.name = name
        self.frames_dir = os.path.join(output_dir, f"frames_{name}")
        self.audio_dir = os.path.join(output_dir, f"audio_{name}")
        for d in [output_dir, self.frames_dir, self.audio_dir]:
            os.makedirs(d, exist_ok=True)

    def cleanup(self):
        """Remove temporary frames and audio after render."""
        for d in [self.frames_dir, self.audio_dir]:
            if os.path.exists(d):
                shutil.rmtree(d)


# ── Font Helper ─────────────────────────────────────────────────────

def get_font(path, size):
    """Load a font safely, falling back to default."""
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


# ── Frame Helpers ───────────────────────────────────────────────────

def make_frame(width, height, color=(0, 0, 0)):
    """Create a blank frame."""
    return Image.new("RGB", (width, height), color)


def save_frame(img, frames_dir, frame_num):
    """Save a frame as a numbered PNG."""
    img.save(os.path.join(frames_dir, f"frame_{frame_num:05d}.png"))


def centered_text(draw, text, y, width, font, fill, stroke_width=3, stroke_fill=(0, 0, 0)):
    """Draw text centered horizontally at the given y position."""
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    x = (width - tw) // 2
    draw.text((x, y), text, font=font, fill=fill,
              stroke_width=stroke_width, stroke_fill=stroke_fill)


def shake_text(draw, text, x, y, font, fill, shake=5, stroke_width=2, stroke_fill=(0, 0, 0)):
    """Draw text with random position jitter."""
    sx = x + random.randint(-shake, shake)
    sy = y + random.randint(-shake, shake)
    draw.text((sx, sy), text, font=font, fill=fill,
              stroke_width=stroke_width, stroke_fill=stroke_fill)


# ── Brand Constants ─────────────────────────────────────────────────
# These are overridden by brand_config.py when you use the kit.
# Edit brand_config.py to set YOUR brand — don't edit these.
try:
    from brand_config import BRAND_HANDLE as _BH, BRAND_URL as _BU, BRAND_NAME as _BN
    BRAND_HANDLE = _BH
    BRAND_URL = _BU
    BRAND_NAME = _BN
except ImportError:
    BRAND_HANDLE = "@yourhandle"
    BRAND_URL = "yoursite.com"
    BRAND_NAME = "YOUR NAME"
MIN_FONT_MOBILE = 28  # Minimum font size for mobile readability
RAPID_FIRE_FRAMES = 10  # Frames per phrase in rapid-fire (was 3-5, council says 8-12)
END_CARD_FRAMES = 60  # 2 seconds at 30fps


# ── Brand Layer: Watermark ──────────────────────────────────────────

def add_watermark(img, width, height, text=BRAND_NAME, opacity=0.4):
    """
    Add persistent corner watermark to a frame.
    Call this AFTER all effects so it stays readable.
    Bottom-right corner, small condensed text.
    """
    draw = ImageDraw.Draw(img)
    wm_font = get_font(FONT_CONDENSED, 32)
    bbox = draw.textbbox((0, 0), text, font=wm_font)
    tw = bbox[2] - bbox[0]
    x = width - tw - 30
    y = height - 55
    # Semi-transparent effect via dim color
    r, g, b = int(255 * opacity), int(255 * opacity), int(255 * opacity)
    draw.text((x, y), text, font=wm_font, fill=(r, g, b))
    return img


# ── Brand Layer: End Card ───────────────────────────────────────────

def generate_end_card(start_frame, frames_dir, width, height,
                      handle=BRAND_HANDLE, url=BRAND_URL, name=BRAND_NAME,
                      duration=END_CARD_FRAMES):
    """
    Generate a 2-second branded end card.
    Glitch-flicker of DREY, then handle + URL fade in.
    Use as the LAST scene in every video.
    Returns frame count.
    """
    f_name = get_font(FONT_CONDENSED, 140)
    f_handle = get_font(FONT_BOLD, 48)
    f_url = get_font(FONT_MONO, 32)

    for i in range(duration):
        img = Image.new("RGB", (width, height), VOID_BLACK)
        draw = ImageDraw.Draw(img)

        if i < 15:
            # Glitch flicker intro
            if i % 3 < 2:
                centered_text(draw, name, height // 2 - 80, width, f_name, CYAN)
            if i % 5 < 2:
                img = glitch_image(img, 15)
                img = chromatic_aberration(img, 8)
        else:
            # Stable brand card
            centered_text(draw, name, height // 2 - 100, width, f_name, CYAN,
                         stroke_width=2)
            if i > 25:
                centered_text(draw, handle, height // 2 + 60, width, f_handle, WHITE,
                             stroke_width=0)
            if i > 35:
                centered_text(draw, url, height // 2 + 130, width, f_url,
                             (120, 120, 120), stroke_width=0)

            # Subtle scanlines on end card
            if i > 20:
                img = scanlines(img, 30)

        save_frame(img, frames_dir, start_frame + i)

    return duration


# ── Brand Layer: Hook Frame ─────────────────────────────────────────

def generate_hook_frame(start_frame, frames_dir, width, height,
                        hook_text, duration=20, color=WHITE, bg=VOID_BLACK):
    """
    Generate a scroll-stopping hook at frame 0.
    The algorithm decides in 500ms — this is your 500ms.
    Big text, maximum contrast, slight shake.
    """
    f_hook = get_font(FONT_CONDENSED, 100 if len(hook_text) < 25 else 72)

    for i in range(duration):
        img = Image.new("RGB", (width, height), bg)
        draw = ImageDraw.Draw(img)

        shake = 8 if i < 10 else 3
        bbox = draw.textbbox((0, 0), hook_text, font=f_hook)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (width - tw) // 2 + random.randint(-shake, shake)
        y = (height - th) // 2 + random.randint(-shake, shake)
        draw.text((x, y), hook_text, font=f_hook, fill=color,
                  stroke_width=4, stroke_fill=(0, 0, 0))

        if i < 5:
            img = chromatic_aberration(img, 10)
        if i > 12:
            img = scanlines(img, 40)

        save_frame(img, frames_dir, start_frame + i)

    return duration


# ── Brand Layer: Rapid Fire (council-paced) ─────────────────────────

def generate_rapid_fire(start_frame, frames_dir, width, height,
                        phrases, frames_per=RAPID_FIRE_FRAMES,
                        font_large=None, font_med=None):
    """
    Rapid-fire phrase sequence with council-approved pacing.
    Each phrase stays on screen for `frames_per` frames (~0.33s at 10 frames).

    phrases: list of (text, color, bg_color) tuples
    Returns frame count.
    """
    if font_large is None:
        font_large = get_font(FONT_CONDENSED, 140)
    if font_med is None:
        font_med = get_font(FONT_BOLD, 60)

    total = len(phrases) * frames_per

    for i in range(total):
        idx = i // frames_per
        if idx >= len(phrases):
            break
        text, color, bg = phrases[idx]

        img = Image.new("RGB", (width, height), bg)
        draw = ImageDraw.Draw(img)

        f = font_large if len(text) < 16 else font_med
        bbox = draw.textbbox((0, 0), text, font=f)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        shake = 15
        x = (width - tw) // 2 + random.randint(-shake, shake)
        y = (height - th) // 2 + random.randint(-shake, shake)
        draw.text((x, y), text, font=f, fill=color,
                  stroke_width=4, stroke_fill=(0, 0, 0))

        img = ytp_fx(img, 12)

        # Intentional inversion ONLY on phrase transitions (emotional peaks)
        if i % frames_per == 0 and random.random() < 0.2:
            img = invert_image(img)

        add_watermark(img, width, height)
        save_frame(img, frames_dir, start_frame + i)

    return total



# ── Visual Effects ──────────────────────────────────────────────────

def glitch_image(img, intensity=10):
    """Shift random horizontal slices — broken VHS look."""
    arr = np.array(img)
    h = arr.shape[0]
    num_slices = random.randint(3, 6 + intensity)
    for _ in range(num_slices):
        y = random.randint(0, h - 20)
        slice_h = random.randint(2, 25)
        shift = random.randint(-intensity * 6, intensity * 6)
        end_y = min(y + slice_h, h)
        arr[y:end_y] = np.roll(arr[y:end_y], shift, axis=1)
    return Image.fromarray(arr)


def chromatic_aberration(img, offset=6):
    """Shift RGB channels apart — classic glitch look."""
    arr = np.array(img)
    result = arr.copy()
    result[:, :, 0] = np.roll(arr[:, :, 0], offset, axis=1)
    result[:, :, 2] = np.roll(arr[:, :, 2], -offset, axis=1)
    return Image.fromarray(result)


def scanlines(img, opacity=60):
    """CRT scanline overlay."""
    arr = np.array(img).astype(np.int16)
    for y in range(0, arr.shape[0], 3):
        arr[y] = np.clip(arr[y] - opacity, 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def vhs_noise(img, amount=25):
    """Add VHS-style random noise."""
    arr = np.array(img).astype(np.int16)
    n = np.random.randint(-amount, amount, arr.shape, dtype=np.int16)
    return Image.fromarray(np.clip(arr + n, 0, 255).astype(np.uint8))


def pixel_sort_region(img, y_start, y_end):
    """Sort pixels in a horizontal band by brightness — datamosh vibes."""
    arr = np.array(img)
    for y in range(max(0, y_start), min(arr.shape[0], y_end)):
        brightness = arr[y, :, 0].astype(int) + arr[y, :, 1].astype(int) + arr[y, :, 2].astype(int)
        order = np.argsort(brightness)
        arr[y] = arr[y][order]
    return Image.fromarray(arr)


def invert_image(img):
    """Color inversion."""
    return Image.fromarray(255 - np.array(img))


def static_frame(width, height):
    """Full-screen random static / noise."""
    arr = np.random.randint(0, 255, (height, width, 3), dtype=np.uint8)
    return Image.fromarray(arr)


def ytp_fx(img, intensity=5):
    """Randomly stack YTP effects based on intensity. The main effect function."""
    if random.random() < 0.55:
        img = glitch_image(img, intensity)
    if random.random() < 0.45:
        img = chromatic_aberration(img, random.randint(3, min(intensity * 2, 20)))
    if random.random() < 0.35:
        img = scanlines(img)
    if random.random() < 0.25:
        img = vhs_noise(img, random.randint(15, max(16, intensity * 4)))
    if random.random() < 0.15 and intensity > 8:
        y = random.randint(0, max(1, img.size[1] - 200))
        img = pixel_sort_region(img, y, y + random.randint(50, 200))
    return img


# ── Audio System ────────────────────────────────────────────────────

class AudioLayer:
    """Base class for audio layers."""
    def render(self, total_samples, sample_rate):
        """Return a numpy array of audio samples."""
        raise NotImplementedError


class AudioDrone(AudioLayer):
    """Sustained sine wave tone."""
    def __init__(self, freq=55, volume=0.1):
        self.freq = freq
        self.volume = volume

    def render(self, total_samples, sample_rate):
        t = np.linspace(0, total_samples / sample_rate, total_samples, False)
        return np.sin(2 * np.pi * self.freq * t) * self.volume


class AudioGlitchBursts(AudioLayer):
    """Random tonal burst hits."""
    def __init__(self, density=6, freqs=None, volume_range=(0.05, 0.15)):
        self.density = density  # bursts per second
        self.freqs = freqs or [110, 220, 330, 440, 660, 880, 1320, 1760]
        self.volume_range = volume_range

    def render(self, total_samples, sample_rate):
        duration = total_samples / sample_rate
        audio = np.zeros(total_samples)
        for _ in range(int(duration * self.density)):
            pos = random.randint(0, max(1, total_samples - sample_rate // 4))
            length = random.randint(sample_rate // 20, sample_rate // 5)
            end = min(pos + length, total_samples)
            bt = np.linspace(0, (end - pos) / sample_rate, end - pos, False)
            freq = random.choice(self.freqs)
            envelope = np.exp(-bt * random.uniform(8, 20))
            vol = random.uniform(*self.volume_range)
            audio[pos:end] += np.sin(2 * np.pi * freq * bt) * envelope * vol
        return audio


class AudioNoiseBursts(AudioLayer):
    """Random static/noise hits."""
    def __init__(self, density=3, volume=0.08):
        self.density = density
        self.volume = volume

    def render(self, total_samples, sample_rate):
        duration = total_samples / sample_rate
        audio = np.zeros(total_samples)
        for _ in range(int(duration * self.density)):
            pos = random.randint(0, max(1, total_samples - 3000))
            length = random.randint(500, 3000)
            end = min(pos + length, total_samples)
            audio[pos:end] += np.random.uniform(-self.volume, self.volume, end - pos)
        return audio


class AudioTyping(AudioLayer):
    """Keyboard click simulation for a portion of the video."""
    def __init__(self, start_pct=0.0, end_pct=1.0, keys_per_sec=12, volume=0.08):
        self.start_pct = start_pct
        self.end_pct = end_pct
        self.keys_per_sec = keys_per_sec
        self.volume = volume

    def render(self, total_samples, sample_rate):
        duration = total_samples / sample_rate
        audio = np.zeros(total_samples)
        start = int(self.start_pct * total_samples)
        end = int(self.end_pct * total_samples)
        section_dur = (end - start) / sample_rate
        for _ in range(int(section_dur * self.keys_per_sec)):
            pos = random.randint(start, max(start + 1, end - 500))
            click_end = min(pos + random.randint(100, 400), total_samples)
            ct = np.linspace(0, (click_end - pos) / sample_rate, click_end - pos, False)
            freq = random.uniform(2500, 5500)
            audio[pos:click_end] += np.sin(2 * np.pi * freq * ct) * np.exp(-ct * 50) * self.volume
        return audio


class AudioDialUp(AudioLayer):
    """Dial-up modem handshake sound."""
    def __init__(self, start_pct=0.0, duration_s=3, volume=0.15):
        self.start_pct = start_pct
        self.duration_s = duration_s
        self.volume = volume

    def render(self, total_samples, sample_rate):
        audio = np.zeros(total_samples)
        start = int(self.start_pct * total_samples)
        length = int(self.duration_s * sample_rate)
        end = min(start + length, total_samples)
        actual_len = end - start
        if actual_len <= 0:
            return audio
        t = np.linspace(0, actual_len / sample_rate, actual_len, False)
        freq = np.linspace(300, 3000, actual_len)
        audio[start:end] += np.sin(2 * np.pi * freq * t) * self.volume
        audio[start:end] += np.sin(2 * np.pi * (freq * 1.5) * t) * (self.volume * 0.5)
        audio[start:end] += np.random.uniform(-0.03, 0.03, actual_len)
        return audio


class AudioHeartbeat(AudioLayer):
    """Pulsing low-frequency beat."""
    def __init__(self, bpm=72, volume=0.15):
        self.bpm = bpm
        self.volume = volume

    def render(self, total_samples, sample_rate):
        audio = np.zeros(total_samples)
        beat_interval = int(sample_rate * 60 / self.bpm)
        for beat_start in range(0, total_samples, beat_interval):
            end = min(beat_start + sample_rate // 4, total_samples)
            bt = np.linspace(0, (end - beat_start) / sample_rate, end - beat_start, False)
            audio[beat_start:end] += np.sin(2 * np.pi * 40 * bt) * np.exp(-bt * 8) * self.volume
        return audio


class AudioRisingDread(AudioLayer):
    """Ascending frequency sweep — tension builder."""
    def __init__(self, start_pct=0.6, end_pct=0.8, freq_start=200, freq_end=2000, volume=0.2):
        self.start_pct = start_pct
        self.end_pct = end_pct
        self.freq_start = freq_start
        self.freq_end = freq_end
        self.volume = volume

    def render(self, total_samples, sample_rate):
        audio = np.zeros(total_samples)
        start = int(self.start_pct * total_samples)
        end = min(int(self.end_pct * total_samples), total_samples)
        length = end - start
        if length <= 0:
            return audio
        t = np.linspace(0, length / sample_rate, length, False)
        freq = np.linspace(self.freq_start, self.freq_end, length)
        envelope = np.linspace(0, self.volume, length)
        audio[start:end] += np.sin(2 * np.pi * freq * t) * envelope
        return audio


class AudioFadeOut(AudioLayer):
    """Fade the last N seconds to silence. Apply last."""
    def __init__(self, seconds=2):
        self.seconds = seconds

    def render(self, total_samples, sample_rate):
        # This returns a multiplier, not additive audio
        return None  # Handled specially in generate_video_audio


class AudioPulse(AudioLayer):
    """Rhythmic pulse — adds energy."""
    def __init__(self, freq=80, pulse_hz=2.0, volume=0.15):
        self.freq = freq
        self.pulse_hz = pulse_hz
        self.volume = volume

    def render(self, total_samples, sample_rate):
        t = np.linspace(0, total_samples / sample_rate, total_samples, False)
        gate = (np.sin(2 * np.pi * self.pulse_hz * t) > 0.7).astype(float)
        return gate * np.sin(2 * np.pi * self.freq * t) * self.volume


class AudioMinorPad(AudioLayer):
    """Eerie minor-third pad for unsettling vibes."""
    def __init__(self, root=55, volume=0.06):
        self.root = root
        self.volume = volume

    def render(self, total_samples, sample_rate):
        t = np.linspace(0, total_samples / sample_rate, total_samples, False)
        # Minor third above root = root * 6/5
        return (np.sin(2 * np.pi * self.root * t) * self.volume +
                np.sin(2 * np.pi * self.root * 1.2 * t) * self.volume * 0.7)


class AudioSignature(AudioLayer):
    """
    2-second branded audio tag for end cards.
    Descending glitch tone → click → silence. Plays at the END of the video.
    """
    def __init__(self, volume=0.3):
        self.volume = volume

    def render(self, total_samples, sample_rate):
        audio = np.zeros(total_samples)
        sig_len = int(2.0 * sample_rate)
        start = max(0, total_samples - sig_len)

        t = np.linspace(0, 2.0, min(sig_len, total_samples - start), False)
        freq = np.linspace(440, 110, len(t))
        tone = np.sin(2 * np.pi * freq * t) * self.volume

        envelope = np.ones(len(t))
        attack = min(int(0.05 * sample_rate), len(t))
        envelope[:attack] = np.linspace(0, 1, attack)
        decay_start = min(int(0.3 * sample_rate), len(t))
        envelope[decay_start:] = np.linspace(1, 0, len(t) - decay_start)
        tone *= envelope

        click_pos = min(int(0.1 * sample_rate), len(t) - 100)
        click_end = min(click_pos + 200, len(t))
        click_t = np.linspace(0, 200 / sample_rate, click_end - click_pos, False)
        tone[click_pos:click_end] += np.sin(2 * np.pi * 2000 * click_t) * np.exp(-click_t * 80) * self.volume

        end = min(start + len(tone), total_samples)
        audio[start:end] = tone[:end - start]
        return audio


# ── Audio Assembly ──────────────────────────────────────────────────

def generate_video_audio(total_frames, fps, audio_dir, layers, sample_rate=44100):
    """
    Generate audio from a list of AudioLayer objects and save as WAV.

    Returns the path to the WAV file.
    """
    duration = total_frames / fps
    total_samples = int(sample_rate * duration)

    audio = np.zeros(total_samples)

    fade_seconds = 0
    for layer in layers:
        if isinstance(layer, AudioFadeOut):
            fade_seconds = layer.seconds
            continue
        rendered = layer.render(total_samples, sample_rate)
        if rendered is not None:
            # Ensure same length
            if len(rendered) > total_samples:
                rendered = rendered[:total_samples]
            elif len(rendered) < total_samples:
                padded = np.zeros(total_samples)
                padded[:len(rendered)] = rendered
                rendered = padded
            audio += rendered

    # Apply fade out
    if fade_seconds > 0:
        fade_samples = min(int(sample_rate * fade_seconds), total_samples)
        audio[-fade_samples:] *= np.linspace(1, 0, fade_samples)

    # Normalize
    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio / peak * 0.8

    # Write WAV
    audio_int = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
    wav_path = os.path.join(audio_dir, "audio.wav")
    with wave.open(wav_path, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(audio_int.tobytes())

    return wav_path


# ── Video Assembly ──────────────────────────────────────────────────

def assemble_video(frames_dir, audio_path, output_path, fps=30):
    """Use ffmpeg to assemble frames + audio into final MP4."""
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", os.path.join(frames_dir, "frame_%05d.png"),
        "-i", audio_path,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ffmpeg error: {result.stderr[-500:]}")
        raise RuntimeError("ffmpeg assembly failed")

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"\n✓ {output_path}")
    print(f"  {size_mb:.1f} MB")


# ── Convenience: Run a full video pipeline ──────────────────────────

def render_video(output_dir, video_name, scenes, audio_layers, fps=30):
    """
    Full pipeline: generate frames from scenes, generate audio, assemble, cleanup.

    scenes: list of (name, scene_function) tuples
            each scene_function takes (start_frame, frames_dir) and returns frame count
    audio_layers: list of AudioLayer instances

    Returns path to final video.
    """
    setup = VideoSetup(output_dir, video_name)
    final_path = os.path.join(output_dir, f"{video_name}.mp4")

    frame = 0
    for name, fn in scenes:
        print(f"  {name} (frame {frame})")
        frame += fn(frame, setup.frames_dir)

    print(f"Total: {frame} frames ({frame/fps:.1f}s)")

    audio_path = generate_video_audio(frame, fps, setup.audio_dir, audio_layers)
    print(f"Audio: {audio_path}")

    print("Assembling...")
    assemble_video(setup.frames_dir, audio_path, final_path, fps)
    setup.cleanup()

    return final_path
