from __future__ import annotations

import argparse
import ctypes
import json
import os
import queue
import random
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
from ctypes import wintypes
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog


PROJECT_DIR = Path(__file__).resolve().parent
SETTINGS_PATH = PROJECT_DIR / "settings.json"
APP_NAME = "AI PET"
STARTUP_CMD_NAME = f"{APP_NAME}.cmd"
TRANSPARENT_COLOR = "#00ff01"
FRAME_MS = 90
CLICK_DRAG_DISTANCE = 6
SURPRISE_FRAMES = 16
IDLE_MIN_FRAMES = 45
IDLE_MAX_FRAMES = 95
IDLE_PAUSE_FRAMES = 24
HAPPY_FRAMES = 70
EXCITED_FRAMES = 55
SLEEPY_FRAMES = 110
MEET_REACTION_FRAMES = 28
SEEK_MIN_FRAMES = 90
SEEK_MAX_FRAMES = 170
SEEK_DURATION_FRAMES = 55
PET_GAP = 12
MIN_WALK_SPEED = 1.1
MAX_WALK_SPEED = 3.0
LOOK_AROUND_FRAMES = 22
LOOK_AROUND_MIN_FRAMES = 85
LOOK_AROUND_MAX_FRAMES = 170
EDGE_BOUNCE_FRAMES = 10
FOLLOW_CURSOR_STOP_DISTANCE = 18
BUBBLE_HIDE_MS = 1600
BUBBLE_MAX_CHARS = 32
SW_RESTORE = 9
MONITOR_DEFAULTTONEAREST = 2
DEV_MODE = False

DEFAULT_SETTINGS = {
    "default_pets": ["claude", "codex", "gemini"],
    "pet_scale": 5,
    "walking_speed_range": [1.1, 3.0],
    "bottom_taskbar_offset": 58,
    "bubbles_enabled": True,
    "startup_enabled": False,
    "gemini_url": "https://gemini.google.com/app",
    "CLAUDE_APP_PATH": "",
    "CODEX_APP_PATH": "",
    "app_paths": {
        "claude": "",
        "codex": "",
    },
}


def debug_log(message: str) -> None:
    if DEV_MODE:
        print(f"[AI PET dev] {message}", flush=True)


@dataclass(frozen=True)
class WorkArea:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def width(self) -> int:
        return max(0, self.right - self.left)

    @property
    def height(self) -> int:
        return max(0, self.bottom - self.top)

    @property
    def center_x(self) -> int:
        return self.left + self.width // 2

    @property
    def center_y(self) -> int:
        return self.top + self.height // 2


@dataclass(frozen=True)
class DisplayMonitor:
    monitor: WorkArea
    work: WorkArea


def merged_settings(raw: dict | None) -> dict:
    settings = DEFAULT_SETTINGS.copy()
    settings["app_paths"] = DEFAULT_SETTINGS["app_paths"].copy()
    if isinstance(raw, dict):
        for key, value in raw.items():
            if key == "app_paths" and isinstance(value, dict):
                app_paths = settings["app_paths"].copy()
                app_paths.update(value)
                settings["app_paths"] = app_paths
            else:
                settings[key] = value
    return settings


def load_settings() -> dict:
    if not SETTINGS_PATH.exists():
        save_settings(DEFAULT_SETTINGS)
        return merged_settings(None)

    try:
        raw = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return merged_settings(None)

    settings = merged_settings(raw)
    if settings != raw:
        save_settings(settings)
    return settings


def save_settings(settings: dict) -> None:
    SETTINGS_PATH.write_text(
        json.dumps(settings, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


SETTINGS = load_settings()


def settings_bool(key: str) -> bool:
    value = SETTINGS.get(key, DEFAULT_SETTINGS[key])
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on"}
    return bool(value)


def settings_int(key: str, minimum: int, maximum: int) -> int:
    value = SETTINGS.get(key, DEFAULT_SETTINGS[key])
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        parsed = int(DEFAULT_SETTINGS[key])
    return min(maximum, max(minimum, parsed))


def settings_float_range(key: str) -> tuple[float, float]:
    value = SETTINGS.get(key, DEFAULT_SETTINGS[key])
    try:
        low, high = value
        low = float(low)
        high = float(high)
    except (TypeError, ValueError):
        low, high = DEFAULT_SETTINGS[key]
    low, high = sorted((max(0.1, low), max(0.1, high)))
    return low, high


def settings_string(key: str) -> str:
    value = SETTINGS.get(key, DEFAULT_SETTINGS[key])
    return value if isinstance(value, str) else str(DEFAULT_SETTINGS[key])


def settings_app_path(key: str) -> str:
    explicit_value = SETTINGS.get(f"{key.upper()}_APP_PATH", "")
    if isinstance(explicit_value, str) and explicit_value:
        return explicit_value

    app_paths = SETTINGS.get("app_paths", {})
    if not isinstance(app_paths, dict):
        app_paths = {}
    value = app_paths.get(key, "")
    if isinstance(value, str) and value:
        return value
    return ""


def update_setting(key: str, value: object) -> None:
    SETTINGS[key] = value
    save_settings(SETTINGS)


def update_app_path(key: str, value: str) -> None:
    app_paths = SETTINGS.get("app_paths", {})
    if not isinstance(app_paths, dict):
        app_paths = {}
    app_paths[key] = value
    SETTINGS["app_paths"] = app_paths
    SETTINGS[f"{key.upper()}_APP_PATH"] = value
    save_settings(SETTINGS)


class RECT(ctypes.Structure):
    _fields_ = (
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG),
    )


class MONITORINFO(ctypes.Structure):
    _fields_ = (
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", RECT),
        ("rcWork", RECT),
        ("dwFlags", wintypes.DWORD),
    )


def rect_to_work_area(rect: RECT) -> WorkArea:
    return WorkArea(
        left=int(rect.left),
        top=int(rect.top),
        right=int(rect.right),
        bottom=int(rect.bottom),
    )


def fallback_work_area(window: tk.Tk | tk.Toplevel) -> WorkArea:
    bottom_offset = settings_int("bottom_taskbar_offset", 0, 400)
    return WorkArea(
        left=0,
        top=0,
        right=max(1, window.winfo_screenwidth()),
        bottom=max(1, window.winfo_screenheight() - bottom_offset),
    )


def monitor_work_area_from_handle(handle: int) -> WorkArea | None:
    if os.name != "nt" or not handle:
        return None

    info = MONITORINFO()
    info.cbSize = ctypes.sizeof(MONITORINFO)
    user32 = ctypes.windll.user32
    user32.GetMonitorInfoW.argtypes = (wintypes.HMONITOR, ctypes.POINTER(MONITORINFO))
    user32.GetMonitorInfoW.restype = wintypes.BOOL
    if not user32.GetMonitorInfoW(handle, ctypes.byref(info)):
        return None
    return rect_to_work_area(info.rcWork)


def display_monitors() -> list[DisplayMonitor]:
    if os.name != "nt":
        return []

    user32 = ctypes.windll.user32
    user32.GetMonitorInfoW.argtypes = (wintypes.HMONITOR, ctypes.POINTER(MONITORINFO))
    user32.GetMonitorInfoW.restype = wintypes.BOOL
    monitors: list[DisplayMonitor] = []
    monitor_enum_proc = ctypes.WINFUNCTYPE(
        wintypes.BOOL,
        wintypes.HMONITOR,
        wintypes.HDC,
        ctypes.POINTER(RECT),
        wintypes.LPARAM,
    )

    @monitor_enum_proc
    def enum_monitor(handle: int, _hdc: int, _rect: RECT, _lparam: int) -> bool:
        info = MONITORINFO()
        info.cbSize = ctypes.sizeof(MONITORINFO)
        if user32.GetMonitorInfoW(handle, ctypes.byref(info)):
            monitors.append(
                DisplayMonitor(
                    monitor=rect_to_work_area(info.rcMonitor),
                    work=rect_to_work_area(info.rcWork),
                )
            )
        return True

    user32.EnumDisplayMonitors.argtypes = (
        wintypes.HDC,
        ctypes.POINTER(RECT),
        monitor_enum_proc,
        wintypes.LPARAM,
    )
    user32.EnumDisplayMonitors.restype = wintypes.BOOL
    user32.EnumDisplayMonitors(None, None, enum_monitor, 0)
    return monitors


def vertical_distance_to_area(y: float, area: WorkArea) -> float:
    if area.top <= y <= area.bottom:
        return 0
    return min(abs(y - area.top), abs(y - area.bottom))


def monitor_work_area_for_point(x: float, y: float) -> WorkArea | None:
    if os.name != "nt":
        return None

    monitors = display_monitors()
    for display in monitors:
        monitor = display.monitor
        if monitor.left <= x < monitor.right and monitor.top <= y < monitor.bottom:
            return display.work

    horizontal_matches = [
        display
        for display in monitors
        if display.monitor.left <= x < display.monitor.right
    ]
    if horizontal_matches:
        work_area = min(
            horizontal_matches,
            key=lambda display: vertical_distance_to_area(y, display.monitor),
        ).work
        debug_log(f"monitor by horizontal range: cursor=({int(x)}, {int(y)}) work={work_area}")
        return work_area

    user32 = ctypes.windll.user32
    user32.MonitorFromPoint.argtypes = (wintypes.POINT, wintypes.DWORD)
    user32.MonitorFromPoint.restype = wintypes.HMONITOR
    point = wintypes.POINT(int(x), int(y))
    handle = user32.MonitorFromPoint(point, MONITOR_DEFAULTTONEAREST)
    work_area = monitor_work_area_from_handle(handle)
    debug_log(f"monitor by nearest point: cursor=({int(x)}, {int(y)}) work={work_area}")
    return work_area


def cursor_position(window: tk.Tk | tk.Toplevel) -> tuple[int, int]:
    if os.name == "nt":
        point = wintypes.POINT()
        if ctypes.windll.user32.GetCursorPos(ctypes.byref(point)):
            return int(point.x), int(point.y)
    return window.winfo_pointerx(), window.winfo_pointery()


def format_geometry_position(x: float, y: float) -> str:
    return f"{int(x):+d}{int(y):+d}"


@dataclass(frozen=True)
class PixelSprite:
    """Small sprite stored as pixel rows so it is cheap and easy to edit."""

    rows: tuple[str, ...]
    palette: dict[str, str]

    @property
    def width(self) -> int:
        return max(len(row) for row in self.rows)

    @property
    def height(self) -> int:
        return len(self.rows)


@dataclass(frozen=True)
class PetProfile:
    key: str
    name: str
    sprite: PixelSprite
    walking_sprites: tuple[PixelSprite, ...]
    surprised_sprite: PixelSprite
    dragged_sprite: PixelSprite
    idle_sprites: tuple[PixelSprite, ...]
    mood_sprites: dict[str, PixelSprite]
    idle_phrases: tuple[str, ...]
    window_title_keywords: tuple[str, ...]
    launch_candidates: tuple[str, ...]
    happy_sprites: tuple[PixelSprite, ...] = ()
    sleeping_sprites: tuple[PixelSprite, ...] = ()
    speed_multiplier: float = 1.0
    idle_countdown_range: tuple[int, int] = (IDLE_MIN_FRAMES, IDLE_MAX_FRAMES)
    idle_pause_frames: int = IDLE_PAUSE_FRAMES
    idle_phrase_chance: float = 0.45
    turn_chance: float = 0.35
    look_countdown_range: tuple[int, int] = (LOOK_AROUND_MIN_FRAMES, LOOK_AROUND_MAX_FRAMES)
    bubble_bg: str = "#fff8dc"
    bubble_fg: str = "#1f2328"
    sparkle_chance: float = 0.0
    drift_factor: float = 1.0
    mirror_by_direction: bool = True
    tiny_hop: bool = False
    cursor_blink: bool = False
    sparkle_particles: bool = False


CLAUDE_SPRITE = PixelSprite(
    rows=(
        "...oooooooooooo...",
        "...oooooooooooo...",
        "...ooBooooooBoo...",
        "...ooBooooooBoo...",
        "oooooooooooooooooo",
        "oooooooooooooooooo",
        "...oooooooooooo...",
        "...oooooooooooo...",
        "....oo..oo..oo....",
        "....oo..oo..oo....",
    ),
    palette={
        "o": "#ed704f",
        "B": "#0d0d0d",
    },
)

CLAUDE_SURPRISED_SPRITE = PixelSprite(
    rows=(
        "...oooooooooooo...",
        "...oo..oooo..oo...",
        "...o.B.oooo.B.o...",
        "...oo..oooo..oo...",
        "oooooooooooooooooo",
        "oooooooooooooooooo",
        "...oooooooooooo...",
        "...oooooooooooo...",
        "....oo..oo..oo....",
        "....oo..oo..oo....",
    ),
    palette={
        "o": "#ed704f",
        "B": "#0d0d0d",
    },
)

CLAUDE_DRAGGED_SPRITE = PixelSprite(
    rows=(
        "...oooooooooooo...",
        "...oBo......oBo...",
        "...oBo......oBo...",
        "...oooooooooooo...",
        "oooooooooooooooooo",
        "oooooooooooooooooo",
        "...oooooooooooo...",
        "...oooooooooooo...",
        "....oo..oo..oo....",
        "....oo..oo..oo....",
    ),
    palette={
        "o": "#ed704f",
        "B": "#0d0d0d",
    },
)

CLAUDE_IDLE_SPRITE = PixelSprite(
    rows=(
        "...oooooooooooo...",
        "...oooooooooooo...",
        "...oooooooooooo...",
        "...oooooooooooo...",
        "oooooooooooooooooo",
        "oooooooooooooooooo",
        "...oooooooooooo...",
        "...oooooooooooo...",
        "....oo..oo..oo....",
        "....oo..oo..oo....",
    ),
    palette={
        "o": "#ed704f",
        "B": "#0d0d0d",
    },
)

CLAUDE_WALK_SPRITE = PixelSprite(
    rows=(
        "...oooooooooooo...",
        "...oooooooooooo...",
        "...ooBooooooBoo...",
        "...ooBooooooBoo...",
        "oooooooooooooooooo",
        "oooooooooooooooooo",
        "...oooooooooooo...",
        "...oooooooooooo...",
        "...oo....oo....oo.",
        "...oo....oo....oo.",
    ),
    palette={
        "o": "#ed704f",
        "B": "#0d0d0d",
    },
)

CLAUDE_HAPPY_SPRITE = PixelSprite(
    rows=(
        "...oooooooooooo...",
        "...oooooooooooo...",
        "...ooBooooooBoo...",
        "...ooBooooooBoo...",
        "oooooooooooooooooo",
        "oooooooooooooooooo",
        "...ooooBBBBoooo...",
        "...oooooooooooo...",
        "....oo..oo..oo....",
        "....oo..oo..oo....",
    ),
    palette={
        "o": "#ed704f",
        "B": "#0d0d0d",
    },
)

CLAUDE_HAPPY_WALK_SPRITE = PixelSprite(
    rows=(
        "...oooooooooooo...",
        "...oooooooooooo...",
        "...ooBooooooBoo...",
        "...ooBooooooBoo...",
        "oooooooooooooooooo",
        "oooooooooooooooooo",
        "...ooooBBBBoooo...",
        "...oooooooooooo...",
        "...oo....oo....oo.",
        "...oo....oo....oo.",
    ),
    palette={
        "o": "#ed704f",
        "B": "#0d0d0d",
    },
)

CLAUDE_SLEEP_SPRITE = PixelSprite(
    rows=(
        "...oooooooooooo...",
        "...oooooooooooo...",
        "...oooooooooooo...",
        "...ooBBooooBBoo...",
        "oooooooooooooooooo",
        "oooooooooooooooooo",
        "...oooooooooooo...",
        "...oooooooooooo...",
        "....oo..oo..oo....",
        "....oo..oo..oo....",
    ),
    palette={
        "o": "#ed704f",
        "B": "#0d0d0d",
    },
)

CLAUDE_PROFILE = PetProfile(
    key="claude",
    name="Claude",
    sprite=CLAUDE_SPRITE,
    walking_sprites=(CLAUDE_SPRITE, CLAUDE_WALK_SPRITE),
    surprised_sprite=CLAUDE_SURPRISED_SPRITE,
    dragged_sprite=CLAUDE_DRAGGED_SPRITE,
    idle_sprites=(CLAUDE_IDLE_SPRITE,),
    mood_sprites={
        "happy": CLAUDE_HAPPY_SPRITE,
        "excited": CLAUDE_DRAGGED_SPRITE,
        "sleepy": CLAUDE_SLEEP_SPRITE,
    },
    idle_phrases=(
        "thinking...",
        "one thought...",
        "let's slow down.",
        "what matters?",
        "quietly planning.",
    ),
    window_title_keywords=("claude",),
    launch_candidates=(
        settings_app_path("claude"),
        "%CLAUDE_APP_PATH%",
        "%LOCALAPPDATA%\\Programs\\Claude\\Claude.exe",
        "%LOCALAPPDATA%\\AnthropicClaude\\Claude.exe",
        "%PROGRAMFILES%\\Claude\\Claude.exe",
        "%PROGRAMFILES(X86)%\\Claude\\Claude.exe",
        "claude:",
    ),
    happy_sprites=(CLAUDE_HAPPY_SPRITE, CLAUDE_HAPPY_WALK_SPRITE),
    sleeping_sprites=(CLAUDE_SLEEP_SPRITE, CLAUDE_IDLE_SPRITE),
    speed_multiplier=0.82,
    idle_countdown_range=(28, 68),
    idle_pause_frames=36,
    idle_phrase_chance=0.72,
    turn_chance=0.22,
    look_countdown_range=(70, 150),
    bubble_bg="#fff1e8",
    bubble_fg="#3a2018",
    tiny_hop=True,
)

CODEX_SPRITE = PixelSprite(
    rows=(
        "..TTTTTTTTTTTTTTTTTT..",
        "..TTTTTTTTTTTTTTTTTT..",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSdddGddddddddddGdddSS",
        "SSdddGddddddddddGdddSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddWWWdddddddddSS",
        "SSddddddddWWWdddddddSS",
        "SSddddddddddddddddddSS",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "....SSSS........SSSS....",
        "....SSSS........SSSS....",
    ),
    palette={
        "T": "#3b414c",
        "S": "#20242c",
        "d": "#101318",
        "G": "#6ef2b1",
        "W": "#dce7f5",
    },
)

CODEX_SURPRISED_SPRITE = PixelSprite(
    rows=(
        "..TTTTTTTTTTTTTTTTTT..",
        "..TTTTTTTTTTTTTTTTTT..",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "SSddddddddddddddddddSS",
        "SSddGGGGddddddGGGGddSS",
        "SSddGGGGddddddGGGGddSS",
        "SSddGGGGddddddGGGGddSS",
        "SSddddddddddddddddddSS",
        "SSddddddYYddYYddddddSS",
        "SSddddddYYddYYddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "....SSSS........SSSS....",
        "....SSSS........SSSS....",
    ),
    palette={
        "T": "#3b414c",
        "S": "#20242c",
        "d": "#101318",
        "G": "#6ef2b1",
        "W": "#dce7f5",
        "Y": "#f6d365",
    },
)

CODEX_DRAGGED_SPRITE = PixelSprite(
    rows=(
        "..TTTTTTTTTTTTTTTTTT..",
        "..TTTTTTTTTTTTTTTTTT..",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "SSddddddddddddddddddSS",
        "SSddGddddddddddGddddSS",
        "SSdddGddddddddddGdddSS",
        "SSddddddddddddddddddSS",
        "SSddddWddddddddWddddSS",
        "SSdddddWddddddWdddddSS",
        "SSddddddWddddWddddddSS",
        "SSdddddddWWWWdddddddSS",
        "SSddddddddddddddddddSS",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "....SSSS........SSSS....",
        "....SSSS........SSSS....",
    ),
    palette={
        "T": "#3b414c",
        "S": "#20242c",
        "d": "#101318",
        "G": "#6ef2b1",
        "W": "#dce7f5",
    },
)

CODEX_IDLE_SPRITE = PixelSprite(
    rows=(
        "..TTTTTTTTTTTTTTTTTT..",
        "..TTTTTTTTTTTTTTTTTT..",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddGddddddddGddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddWWWdddddddddSS",
        "SSddddddddWWWdddddddSS",
        "SSddddddddddddddddddSS",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "....SSSS........SSSS....",
        "....SSSS........SSSS....",
    ),
    palette={
        "T": "#3b414c",
        "S": "#20242c",
        "d": "#101318",
        "G": "#6ef2b1",
        "W": "#dce7f5",
    },
)

CODEX_WALK_SPRITE = PixelSprite(
    rows=(
        "..TTTTTTTTTTTTTTTTTT..",
        "..TTTTTTTTTTTTTTTTTT..",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSdddGddddddddddGdddSS",
        "SSdddGddddddddddGdddSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddWWWdddddddddSS",
        "SSddddddddWWWdddddddSS",
        "SSddddddddddddddddddSS",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "..SSSS..........SSSS..",
        "....SSSS......SSSS....",
    ),
    palette={
        "T": "#3b414c",
        "S": "#20242c",
        "d": "#101318",
        "G": "#6ef2b1",
        "W": "#dce7f5",
    },
)

CODEX_HAPPY_SPRITE = PixelSprite(
    rows=(
        "..TTTTTTTTTTTTTTTTTT..",
        "..TTTTTTTTTTTTTTTTTT..",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "SSddddddddddddddddddSS",
        "SSddGGddddddddGGddddSS",
        "SSddGGddddddddGGddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddWWWWWWWWddddddSS",
        "SSddddWddddddWddddddSS",
        "SSdddddWWWWWWdddddddSS",
        "SSddddddddddddddddddSS",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "....SSSS........SSSS....",
        "....SSSS........SSSS....",
    ),
    palette={
        "T": "#3b414c",
        "S": "#20242c",
        "d": "#101318",
        "G": "#6ef2b1",
        "W": "#dce7f5",
    },
)

CODEX_HAPPY_BLINK_SPRITE = PixelSprite(
    rows=(
        "..TTTTTTTTTTTTTTTTTT..",
        "..TTTTTTTTTTTTTTTTTT..",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "SSddddddddddddddddddSS",
        "SSdddGGddddddGGdddddSS",
        "SSdddGGddddddGGdddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddWWWWWWWWddddddSS",
        "SSddddWddddddWddddddSS",
        "SSdddddWWWWWWdddddddSS",
        "SSddddddddddddddddddSS",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "..SSSS..........SSSS..",
        "....SSSS......SSSS....",
    ),
    palette={
        "T": "#3b414c",
        "S": "#20242c",
        "d": "#101318",
        "G": "#6ef2b1",
        "W": "#dce7f5",
    },
)

CODEX_SLEEP_SPRITE = PixelSprite(
    rows=(
        "..TTTTTTTTTTTTTTTTTT..",
        "..TTTTTTTTTTTTTTTTTT..",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddggddddddggddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddddddddddddddSS",
        "SSddddddWWWdddddddddSS",
        "SSddddddddWWWdddddddSS",
        "SSddddddddddddddddddSS",
        "SSSSSSSSSSSSSSSSSSSSSS",
        "....SSSS........SSSS....",
        "....SSSS........SSSS....",
    ),
    palette={
        "T": "#3b414c",
        "S": "#20242c",
        "d": "#101318",
        "g": "#315f49",
        "W": "#dce7f5",
    },
)

CODEX_PROFILE = PetProfile(
    key="codex",
    name="Codex",
    sprite=CODEX_SPRITE,
    walking_sprites=(CODEX_SPRITE, CODEX_WALK_SPRITE),
    surprised_sprite=CODEX_SURPRISED_SPRITE,
    dragged_sprite=CODEX_DRAGGED_SPRITE,
    idle_sprites=(CODEX_IDLE_SPRITE,),
    mood_sprites={
        "happy": CODEX_HAPPY_SPRITE,
        "excited": CODEX_DRAGGED_SPRITE,
        "sleepy": CODEX_SLEEP_SPRITE,
    },
    idle_phrases=("> ready", "$ inspect", "git diff?", "run tests", "ship --small"),
    window_title_keywords=("codex",),
    launch_candidates=(
        settings_app_path("codex"),
        "%CODEX_APP_PATH%",
        "%LOCALAPPDATA%\\Programs\\Codex\\Codex.exe",
        "%LOCALAPPDATA%\\OpenAI\\Codex\\Codex.exe",
        "%PROGRAMFILES%\\Codex\\Codex.exe",
        "%PROGRAMFILES(X86)%\\Codex\\Codex.exe",
    ),
    happy_sprites=(CODEX_HAPPY_SPRITE, CODEX_HAPPY_BLINK_SPRITE),
    sleeping_sprites=(CODEX_SLEEP_SPRITE, CODEX_IDLE_SPRITE),
    speed_multiplier=1.28,
    idle_countdown_range=(52, 105),
    idle_pause_frames=18,
    idle_phrase_chance=0.58,
    turn_chance=0.42,
    look_countdown_range=(55, 120),
    bubble_bg="#101318",
    bubble_fg="#6ef2b1",
    cursor_blink=True,
)

GEMINI_SPRITE = PixelSprite(
    rows=(
        "........PP........",
        ".......PPPP.......",
        "......PBBBBP......",
        ".....PBBBBBBP.....",
        "....PBBggggBBP....",
        "...PBBgBggBgBBP...",
        "..PBBggggggggBBP..",
        ".PBBBBggggBBBBBBP.",
        "..PBBggggggggBBP..",
        "...PBBggggggBBP...",
        "....PBBggggBBP....",
        ".....PBBBBBBP.....",
        "......PBBBBP......",
        "....BB......BB....",
        "....BB......BB....",
    ),
    palette={
        "P": "#8f7cff",
        "B": "#5aa7ff",
        "g": "#d7f3ff",
    },
)

GEMINI_SURPRISED_SPRITE = PixelSprite(
    rows=(
        "........PP........",
        ".......PPPP.......",
        "......PBBBBP......",
        ".....PBBBBBBP.....",
        "....PBBGGGGBBP....",
        "...PBBGYYGYYGBBP...",
        "..PBBGGGGGGGGBBP..",
        ".PBBBBggggBBBBBBP.",
        "..PBBggYYggYYBBP..",
        "...PBBggggggBBP...",
        "....PBBggggBBP....",
        ".....PBBBBBBP.....",
        "......PBBBBP......",
        "....BB......BB....",
        "....BB......BB....",
    ),
    palette={
        "P": "#8f7cff",
        "B": "#5aa7ff",
        "g": "#d7f3ff",
        "G": "#ffffff",
        "Y": "#2c245e",
    },
)

GEMINI_DRAGGED_SPRITE = PixelSprite(
    rows=(
        "........PP........",
        ".......PPPP.......",
        "......PBBBBP......",
        ".....PBBBBBBP.....",
        "....PBBGGGGBBP....",
        "...PBBGYGGYGBBP...",
        "..PBBGGGGGGGGBBP..",
        ".PBBBBBggBBBBBBBP.",
        "..PBBggggggggBBP..",
        "...PBBgYYYYgBBP...",
        "....PBBggggBBP....",
        ".....PBBBBBBP.....",
        "......PBBBBP......",
        "....BB......BB....",
        "....BB......BB....",
    ),
    palette={
        "P": "#8f7cff",
        "B": "#5aa7ff",
        "g": "#d7f3ff",
        "G": "#ffffff",
        "Y": "#2c245e",
    },
)

GEMINI_IDLE_SPRITE = PixelSprite(
    rows=(
        "........PP........",
        ".......PPPP.......",
        "......PBBBBP......",
        ".....PBBBBBBP.....",
        "....PBBggggBBP....",
        "...PBBggggggBBP...",
        "..PBBggggggggBBP..",
        ".PBBBBggggBBBBBBP.",
        "..PBBggggggggBBP..",
        "...PBBgBggBgBBP...",
        "....PBBggggBBP....",
        ".....PBBBBBBP.....",
        "......PBBBBP......",
        "....BB......BB....",
        "....BB......BB....",
    ),
    palette={
        "P": "#8f7cff",
        "B": "#5aa7ff",
        "g": "#d7f3ff",
    },
)

GEMINI_WALK_SPRITE = PixelSprite(
    rows=(
        "........PP........",
        ".......PPPP.......",
        "......PBBBBP......",
        ".....PBBBBBBP.....",
        "....PBBggggBBP....",
        "...PBBgBggBgBBP...",
        "..PBBggggggggBBP..",
        ".PBBBBggggBBBBBBP.",
        "..PBBggggggggBBP..",
        "...PBBggggggBBP...",
        "....PBBggggBBP....",
        ".....PBBBBBBP.....",
        "......PBBBBP......",
        "...BB........BB...",
        ".....BB....BB.....",
    ),
    palette={
        "P": "#8f7cff",
        "B": "#5aa7ff",
        "g": "#d7f3ff",
    },
)

GEMINI_HAPPY_SPRITE = PixelSprite(
    rows=(
        "........PP........",
        ".......PPPP.......",
        "......PBBBBP......",
        ".....PBBBBBBP.....",
        "....PBBGGGGBBP....",
        "...PBBGgGGgGBBP...",
        "..PBBGGGGGGGGBBP..",
        ".PBBBBggggBBBBBBP.",
        "..PBBggggggggBBP..",
        "...PBBggYYggBBP...",
        "....PBBggggBBP....",
        ".....PBBBBBBP.....",
        "......PBBBBP......",
        "....BB......BB....",
        "....BB......BB....",
    ),
    palette={
        "P": "#8f7cff",
        "B": "#5aa7ff",
        "g": "#d7f3ff",
        "G": "#ffffff",
        "Y": "#2c245e",
    },
)

GEMINI_HAPPY_SPARK_SPRITE = PixelSprite(
    rows=(
        "........PP........",
        ".......PPPP.......",
        "......PBBBBP......",
        ".....PBBBBBBP.....",
        "....PBBGGGGBBP....",
        "...PBBGgGGgGBBP...",
        "..PBBGGGGGGGGBBP..",
        ".PBBBBggggBBBBBBP.",
        "..PBBggggggggBBP..",
        "...PBBggYYggBBP...",
        "....PBBggggBBP....",
        ".....PBBBBBBP.....",
        "......PBBBBP......",
        "...BB........BB...",
        ".....BB....BB.....",
    ),
    palette={
        "P": "#8f7cff",
        "B": "#5aa7ff",
        "g": "#d7f3ff",
        "G": "#ffffff",
        "Y": "#2c245e",
    },
)

GEMINI_SLEEP_SPRITE = PixelSprite(
    rows=(
        "........PP........",
        ".......PPPP.......",
        "......PBBBBP......",
        ".....PBBBBBBP.....",
        "....PBBggggBBP....",
        "...PBBggggggBBP...",
        "..PBBggggggggBBP..",
        ".PBBBBggggBBBBBBP.",
        "..PBBgBggBgBgBBP..",
        "...PBBggggggBBP...",
        "....PBBggggBBP....",
        ".....PBBBBBBP.....",
        "......PBBBBP......",
        "....BB......BB....",
        "....BB......BB....",
    ),
    palette={
        "P": "#8f7cff",
        "B": "#5aa7ff",
        "g": "#d7f3ff",
    },
)

GEMINI_PROFILE = PetProfile(
    key="gemini",
    name="Gemini",
    sprite=GEMINI_SPRITE,
    walking_sprites=(GEMINI_SPRITE, GEMINI_WALK_SPRITE),
    surprised_sprite=GEMINI_SURPRISED_SPRITE,
    dragged_sprite=GEMINI_DRAGGED_SPRITE,
    idle_sprites=(GEMINI_IDLE_SPRITE,),
    mood_sprites={
        "happy": GEMINI_HAPPY_SPRITE,
        "excited": GEMINI_DRAGGED_SPRITE,
        "sleepy": GEMINI_SLEEP_SPRITE,
    },
    idle_phrases=("sparkle.", "compare?", "option A/B?", "soft signal.", "maybe both."),
    window_title_keywords=("gemini",),
    launch_candidates=(
        settings_string("gemini_url"),
    ),
    happy_sprites=(GEMINI_HAPPY_SPRITE, GEMINI_HAPPY_SPARK_SPRITE),
    sleeping_sprites=(GEMINI_SLEEP_SPRITE, GEMINI_IDLE_SPRITE),
    speed_multiplier=0.72,
    idle_countdown_range=(60, 125),
    idle_pause_frames=30,
    idle_phrase_chance=0.62,
    turn_chance=0.18,
    look_countdown_range=(105, 220),
    bubble_bg="#eef6ff",
    bubble_fg="#2c245e",
    sparkle_chance=0.55,
    drift_factor=0.72,
    sparkle_particles=True,
)

PET_PROFILES = {
    CLAUDE_PROFILE.key: CLAUDE_PROFILE,
    CODEX_PROFILE.key: CODEX_PROFILE,
    GEMINI_PROFILE.key: GEMINI_PROFILE,
}


class DesktopPet:
    def __init__(
        self,
        window: tk.Tk | tk.Toplevel,
        profile: PetProfile,
        world: PetWorld | None = None,
        start_index: int = 0,
        total_pets: int = 1,
    ) -> None:
        self.world = world
        self.window = window
        self.window.title(APP_NAME)
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.window.attributes("-transparentcolor", TRANSPARENT_COLOR)
        self.window.configure(bg=TRANSPARENT_COLOR)

        # Tool windows are less intrusive on Windows and usually stay out of Alt-Tab.
        try:
            self.window.attributes("-toolwindow", True)
        except tk.TclError:
            pass

        self.scale = settings_int("pet_scale", 1, 12)
        self.profile = profile
        self.sprite = self.profile.sprite
        self.sprite_width, self.sprite_height = self.profile_sprite_size()
        self.canvas = tk.Canvas(
            self.window,
            width=self.sprite_width,
            height=self.sprite_height + self.scale,
            bg=TRANSPARENT_COLOR,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()

        self.work_area = fallback_work_area(self.window)
        self.update_work_area_for_point(self.work_area.center_x, self.work_area.center_y)
        if total_pets > 1:
            self.x = self.start_x_for_group(start_index)
        else:
            min_x, _min_y, max_x, _max_y = self.screen_bounds()
            self.x = random.randint(min_x + 20, max(min_x + 21, max_x - 20))
        self.y = self.work_area.bottom - self.sprite_height
        self.direction = 1 if start_index % 2 == 0 else -1
        self.speed = self.random_speed()
        self.dx = self.direction * self.speed
        self.frame = 0
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        self.press_screen_x = 0
        self.press_screen_y = 0
        self.is_dragging = False
        self.has_dragged = False
        self.drag_bubble_shown = False
        self.surprise_ticks = 0
        self.idle_countdown = self.random_idle_countdown()
        self.idle_ticks = 0
        self.idle_sprite_index = 0
        self.mood = "normal"
        self.mood_ticks = 0
        self.idle_cycles_since_interaction = 0
        self.meet_ticks = 0
        self.seek_countdown = random.randint(SEEK_MIN_FRAMES, SEEK_MAX_FRAMES)
        self.seek_ticks = 0
        self.seek_target: DesktopPet | None = None
        self.look_ticks = 0
        self.look_countdown = self.random_look_countdown()
        self.edge_bounce_ticks = 0
        self.follow_cursor = False
        self.bubble_after_id: str | None = None
        self.bubble = self.create_bubble_window()
        self.bubble_label = tk.Label(
            self.bubble,
            text="",
            bg="#fff8dc",
            fg="#1f2328",
            padx=6,
            pady=3,
            font=("Segoe UI", 8),
            bd=1,
            relief=tk.SOLID,
        )
        self.bubble_label.pack()
        self.apply_bubble_style()
        self.bubble.withdraw()

        self.menu = tk.Menu(self.window, tearoff=0)
        self.build_menu()

        self.window.bind("<Escape>", lambda _event: self.window.destroy())
        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)
        self.canvas.bind("<Button-3>", self.show_menu)

        self.draw()
        self.place_window()
        self.tick()

    def start_x_for_group(self, start_index: int) -> int:
        spacing = self.sprite_width + 36
        min_x, _min_y, max_x, _max_y = self.screen_bounds()
        return min(min_x + 20 + start_index * spacing, max(min_x, max_x - 20))

    def update_work_area_for_point(self, x: float, y: float) -> None:
        self.work_area = monitor_work_area_for_point(x, y) or fallback_work_area(self.window)

    def create_bubble_window(self) -> tk.Toplevel:
        bubble = tk.Toplevel(self.window)
        bubble.overrideredirect(True)
        bubble.attributes("-topmost", True)
        bubble.configure(bg=TRANSPARENT_COLOR)
        try:
            bubble.attributes("-transparentcolor", TRANSPARENT_COLOR)
            bubble.attributes("-toolwindow", True)
        except tk.TclError:
            pass
        return bubble

    def random_speed(self) -> float:
        min_speed, max_speed = settings_float_range("walking_speed_range")
        return round(random.uniform(min_speed, max_speed) * self.profile.speed_multiplier, 2)

    def random_idle_countdown(self) -> int:
        min_frames, max_frames = self.profile.idle_countdown_range
        return random.randint(min_frames, max_frames)

    def random_look_countdown(self) -> int:
        min_frames, max_frames = self.profile.look_countdown_range
        return random.randint(min_frames, max_frames)

    def apply_bubble_style(self) -> None:
        self.bubble_label.configure(bg=self.profile.bubble_bg, fg=self.profile.bubble_fg)

    def profile_sprite_size(self) -> tuple[int, int]:
        sprites = (
            self.profile.sprite,
            *self.profile.walking_sprites,
            self.profile.surprised_sprite,
            self.profile.dragged_sprite,
            *self.profile.idle_sprites,
            *self.profile.mood_sprites.values(),
            *self.profile.happy_sprites,
            *self.profile.sleeping_sprites,
        )
        width = max(sprite.width for sprite in sprites) * self.scale
        height = max(sprite.height for sprite in sprites) * self.scale
        return width, height

    def set_direction(self, direction: int) -> None:
        self.direction = 1 if direction >= 0 else -1
        self.dx = self.direction * self.speed

    def start_drag(self, event: tk.Event) -> None:
        self.is_dragging = True
        self.has_dragged = False
        self.drag_bubble_shown = False
        self.drag_offset_x = event.x
        self.drag_offset_y = event.y
        self.press_screen_x, self.press_screen_y = cursor_position(self.window)
        self.update_work_area_for_point(self.press_screen_x, self.press_screen_y)

    def drag(self, event: tk.Event) -> None:
        pointer_x, pointer_y = cursor_position(self.window)
        distance_x = abs(pointer_x - self.press_screen_x)
        distance_y = abs(pointer_y - self.press_screen_y)
        if max(distance_x, distance_y) < CLICK_DRAG_DISTANCE:
            return

        self.has_dragged = True
        if not self.drag_bubble_shown:
            self.show_bubble("woah!")
            self.drag_bubble_shown = True
        self.update_work_area_for_point(pointer_x, pointer_y)
        self.x = pointer_x - self.drag_offset_x
        self.y = pointer_y - self.drag_offset_y
        self.draw()
        self.place_window()

    def stop_drag(self, _event: tk.Event) -> None:
        self.is_dragging = False
        if not self.has_dragged:
            self.react_to_click()
        else:
            self.idle_ticks = 0
            self.idle_countdown = self.random_idle_countdown()
            self.idle_cycles_since_interaction = 0
            self.set_mood("excited", EXCITED_FRAMES)
            self.draw()

    def show_menu(self, event: tk.Event) -> None:
        self.build_menu()
        self.menu.tk_popup(event.x_root, event.y_root)

    def build_menu(self) -> None:
        self.menu.delete(0, tk.END)
        self.menu.add_command(label=f"Mood: {self.mood.title()}", state=tk.DISABLED)
        self.menu.add_command(
            label=f"Follow cursor: {'On' if self.follow_cursor else 'Off'}",
            command=self.toggle_follow_cursor,
        )
        self.menu.add_separator()
        self.add_quick_action_menu()
        self.menu.add_separator()
        for profile in PET_PROFILES.values():
            label = f"Switch to {profile.name}"
            self.menu.add_command(label=label, command=lambda item=profile: self.set_profile(item))
        self.menu.add_separator()
        if self.world is not None and len(self.world.pets) > 1:
            self.menu.add_command(label="Gather pets", command=self.world.gather)
            self.menu.add_command(label="Scatter pets", command=self.world.scatter)
            self.menu.add_separator()
        if os.name == "nt" and self.world is not None:
            if startup_is_enabled():
                self.menu.add_command(label="Disable startup", command=self.world.disable_startup)
            else:
                self.menu.add_command(label="Enable startup", command=self.world.enable_startup)
            self.menu.add_separator()
        self.menu.add_command(label="Quit this pet", command=self.window.destroy)
        self.menu.add_command(label="Quit all", command=self.window.quit)

    def add_quick_action_menu(self) -> None:
        self.menu.add_command(label=f"Ask {self.profile.name}", command=self.activate_pet_app)
        self.menu.add_command(label=f"Open {self.profile.name}", command=self.activate_pet_app)
        self.menu.add_command(label="Test app launch", command=self.test_app_launch)
        self.menu.add_command(
            label=f"Configure {self.profile.name} launch...",
            command=self.configure_launch_target,
        )

        if self.profile.key == "codex":
            self.menu.add_command(label="Open project folder", command=open_project_folder)
            self.menu.add_command(label="Open terminal here", command=open_terminal_here)

        prompt_menu = tk.Menu(self.menu, tearoff=0)
        for label, prompt in quick_prompts_for(self.profile):
            prompt_menu.add_command(
                label=label,
                command=lambda text=prompt: self.copy_quick_prompt(text),
            )
        self.menu.add_cascade(label="Copy quick prompt", menu=prompt_menu)

    def copy_quick_prompt(self, prompt: str) -> None:
        self.window.clipboard_clear()
        self.window.clipboard_append(prompt)
        self.set_mood("happy", HAPPY_FRAMES)
        self.show_bubble("copied prompt")
        self.draw()

    def toggle_follow_cursor(self) -> None:
        self.follow_cursor = not self.follow_cursor
        self.look_ticks = 0
        self.seek_ticks = 0
        self.seek_target = None
        if self.follow_cursor:
            self.set_mood("excited", EXCITED_FRAMES)
        self.build_menu()

    def set_profile(self, profile: PetProfile) -> None:
        self.profile = profile
        self.sprite = self.profile.sprite
        self.sprite_width, self.sprite_height = self.profile_sprite_size()
        self.canvas.configure(width=self.sprite_width, height=self.sprite_height + self.scale)
        self.surprise_ticks = 0
        self.idle_countdown = self.random_idle_countdown()
        self.idle_ticks = 0
        self.mood = "normal"
        self.mood_ticks = 0
        self.idle_cycles_since_interaction = 0
        self.speed = self.random_speed()
        self.dx = self.direction * self.speed
        self.window.title(APP_NAME)
        self.apply_bubble_style()
        self.build_menu()
        self.draw()
        self.place_window()

    def screen_bounds(self) -> tuple[int, int, int, int]:
        """Bounds for the active monitor work area, including unusual layouts."""
        min_x = self.work_area.left
        min_y = self.work_area.top
        max_x = max(min_x, self.work_area.right - self.sprite_width)
        max_y = max(min_y, self.work_area.bottom - self.sprite_height)
        return min_x, min_y, max_x, max_y

    def place_window(self) -> None:
        min_x, min_y, max_x, max_y = self.screen_bounds()
        self.x = min(max(self.x, min_x), max_x)
        self.y = min(max(self.y, min_y), max_y)
        self.window.geometry(format_geometry_position(self.x, self.y))
        if self.bubble.state() == "normal":
            self.place_bubble()

    def show_bubble(self, text: str, duration_ms: int = BUBBLE_HIDE_MS) -> None:
        if not settings_bool("bubbles_enabled"):
            self.hide_bubble()
            return

        if self.bubble_after_id is not None:
            self.window.after_cancel(self.bubble_after_id)

        if len(text) > BUBBLE_MAX_CHARS:
            text = text[: BUBBLE_MAX_CHARS - 3].rstrip() + "..."

        self.bubble_label.configure(text=text)
        self.bubble.update_idletasks()
        self.place_bubble()
        self.bubble.deiconify()
        self.bubble_after_id = self.window.after(duration_ms, self.hide_bubble)

    def hide_bubble(self) -> None:
        self.bubble_after_id = None
        if self.bubble.winfo_exists():
            self.bubble.withdraw()

    def place_bubble(self) -> None:
        bubble_width = self.bubble.winfo_reqwidth()
        bubble_height = self.bubble.winfo_reqheight()
        x = int(self.x + self.sprite_width / 2 - bubble_width / 2)
        y = int(self.y - bubble_height - 8)
        x = min(max(self.work_area.left, x), max(self.work_area.left, self.work_area.right - bubble_width))
        y = min(max(self.work_area.top, y), max(self.work_area.top, self.work_area.bottom - bubble_height))
        self.bubble.geometry(format_geometry_position(x, y))

    def tick(self) -> None:
        if not self.is_dragging:
            self.frame += 1
            self.tick_mood()
            if self.meet_ticks > 0:
                self.meet_ticks -= 1
            elif self.surprise_ticks > 0:
                self.surprise_ticks -= 1
            elif self.follow_cursor:
                self.follow_pointer()
            elif self.idle_ticks > 0:
                self.idle_ticks -= 1
                if self.idle_ticks == 0:
                    self.idle_countdown = self.random_idle_countdown()
                    if self.idle_cycles_since_interaction >= 3:
                        self.set_mood("sleepy", SLEEPY_FRAMES)
                    if random.random() < self.profile.turn_chance:
                        self.turn_around()
            else:
                self.idle_countdown -= 1
                if self.idle_countdown <= 0:
                    self.start_idle()
                    self.draw()
                    self.place_window()
                    if self.window.winfo_exists():
                        self.window.after(FRAME_MS, self.tick)
                    return

                if self.look_ticks > 0:
                    self.look_ticks -= 1
                    if self.look_ticks % 7 == 0:
                        self.turn_around(change_speed=False)
                else:
                    self.look_countdown -= 1
                    if self.look_countdown <= 0:
                        self.start_look_around()
                    else:
                        self.update_seek_behavior()
                        self.x += self.dx * self.profile.drift_factor

                self.avoid_peer_overlap()
                self.check_for_meeting()

                self.soft_bounce_from_edges()

                if self.frame % 55 == 0 and random.random() < self.profile.turn_chance:
                    self.turn_around()

            self.draw()
            self.place_window()

        if self.window.winfo_exists():
            self.window.after(FRAME_MS, self.tick)

    def draw(self) -> None:
        self.canvas.delete("all")
        sprite = self.current_sprite()

        if self.profile.tiny_hop and self.is_walking():
            y_bob = 0 if self.frame % 8 < 3 else 2
        elif self.is_dragging and self.has_dragged:
            y_bob = 2 if self.frame % 4 < 2 else -1
        elif self.meet_ticks > 0:
            y_bob = 0
        elif self.surprise_ticks > 0:
            y_bob = 0
        elif self.idle_ticks > 0:
            y_bob = 0
        elif self.look_ticks > 0:
            y_bob = 0
        elif self.edge_bounce_ticks > 0:
            y_bob = 2 if self.frame % 4 < 2 else 0
        elif self.mood == "excited":
            y_bob = 2 if self.frame % 4 < 2 else 0
        elif self.mood == "sleepy":
            y_bob = 0
        else:
            y_bob = 1 if self.frame % 8 in (1, 2, 3) else 0

        self.draw_sprite(sprite, y_bob)

        if self.profile.cursor_blink:
            self.draw_cursor_blink(y_bob)

        if self.profile.sparkle_particles:
            self.draw_sparkle_particles(y_bob)
        elif self.profile.sparkle_chance > 0 and random.random() < self.profile.sparkle_chance:
            self.draw_sparkles(y_bob)

    def current_sprite(self) -> PixelSprite:
        if self.is_dragging and self.has_dragged:
            return self.profile.dragged_sprite
        if self.meet_ticks > 0 or self.surprise_ticks > 0:
            return self.profile.surprised_sprite
        if self.idle_ticks > 0 and self.profile.idle_sprites:
            return self.profile.idle_sprites[self.idle_sprite_index]
        if self.mood == "happy" and self.profile.happy_sprites:
            return self.profile.happy_sprites[(self.frame // 6) % len(self.profile.happy_sprites)]
        if self.mood == "sleepy" and self.profile.sleeping_sprites:
            return self.profile.sleeping_sprites[(self.frame // 12) % len(self.profile.sleeping_sprites)]
        if self.mood != "normal" and self.mood in self.profile.mood_sprites:
            return self.profile.mood_sprites[self.mood]
        if self.is_walking() and self.profile.walking_sprites:
            return self.profile.walking_sprites[(self.frame // 5) % len(self.profile.walking_sprites)]
        return self.profile.sprite

    def is_walking(self) -> bool:
        return (
            not self.is_dragging
            and self.meet_ticks == 0
            and self.surprise_ticks == 0
            and self.idle_ticks == 0
            and self.look_ticks == 0
            and self.mood == "normal"
        )

    def draw_sprite(self, sprite: PixelSprite, y_bob: int) -> None:
        mirror = self.profile.mirror_by_direction and self.direction < 0
        for row_index, row in enumerate(sprite.rows):
            for col_index, pixel in enumerate(row):
                color = sprite.palette.get(pixel)
                if color is None:
                    continue

                draw_col = sprite.width - col_index - 1 if mirror else col_index
                left = draw_col * self.scale
                top = row_index * self.scale + y_bob
                self.canvas.create_rectangle(
                    left,
                    top,
                    left + self.scale,
                    top + self.scale,
                    fill=color,
                    outline=color,
                )

    def draw_sparkles(self, y_bob: int) -> None:
        sparkle_color = "#ffffff" if self.frame % 2 == 0 else "#d7f3ff"
        sparkle_points = (
            (2, 2),
            (self.sprite.width - 3, 3),
            (self.sprite.width // 2, 1),
        )
        for col, row in sparkle_points:
            if random.random() > 0.55:
                continue
            center_x = col * self.scale + self.scale / 2
            center_y = row * self.scale + self.scale / 2 + y_bob
            radius = max(2, self.scale // 2)
            self.canvas.create_line(
                center_x - radius,
                center_y,
                center_x + radius,
                center_y,
                fill=sparkle_color,
                width=1,
            )
            self.canvas.create_line(
                center_x,
                center_y - radius,
                center_x,
                center_y + radius,
                fill=sparkle_color,
                width=1,
            )

    def draw_sparkle_particles(self, y_bob: int) -> None:
        colors = ("#ffffff", "#d7f3ff", "#8f7cff")
        particle_count = 4
        for index in range(particle_count):
            phase = (self.frame + index * 11) % 36
            side = -1 if index % 2 == 0 else 1
            drift = phase / 36
            center_x = self.sprite_width / 2 + side * (self.sprite_width * (0.32 + drift * 0.16))
            center_y = self.sprite_height * (0.18 + index * 0.12) + y_bob - drift * self.scale
            radius = max(1, self.scale // 3)
            color = colors[index % len(colors)]
            self.canvas.create_oval(
                center_x - radius,
                center_y - radius,
                center_x + radius,
                center_y + radius,
                fill=color,
                outline=color,
            )
            if phase % 12 < 6:
                self.canvas.create_line(
                    center_x - radius * 2,
                    center_y,
                    center_x + radius * 2,
                    center_y,
                    fill=color,
                    width=1,
                )

    def draw_cursor_blink(self, y_bob: int) -> None:
        if self.frame % 14 >= 7:
            return

        cursor_width = max(2, self.scale)
        cursor_height = max(5, self.scale * 2)
        cursor_col = 15
        if self.profile.mirror_by_direction and self.direction < 0:
            cursor_col = max(0, self.sprite.width - cursor_col - 1)
        left = cursor_col * self.scale
        top = 9 * self.scale + y_bob
        self.canvas.create_rectangle(
            left,
            top,
            left + cursor_width,
            top + cursor_height,
            fill="#6ef2b1",
            outline="#6ef2b1",
        )

    def follow_pointer(self) -> None:
        pointer_x, pointer_y = cursor_position(self.window)
        self.update_work_area_for_point(pointer_x, pointer_y)
        target_x = pointer_x - self.sprite_width / 2
        distance = target_x - self.x
        if abs(distance) <= FOLLOW_CURSOR_STOP_DISTANCE:
            return

        self.set_direction(1 if distance > 0 else -1)
        step = min(abs(distance), self.speed + 1.0)
        self.x += self.direction * step * self.profile.drift_factor
        self.avoid_peer_overlap()
        self.soft_bounce_from_edges()

    def start_look_around(self) -> None:
        self.look_ticks = LOOK_AROUND_FRAMES
        self.look_countdown = self.random_look_countdown()
        self.seek_ticks = 0
        self.seek_target = None

    def soft_bounce_from_edges(self) -> None:
        min_x, _min_y, max_x, _max_y = self.screen_bounds()
        if self.x <= min_x:
            self.x = min_x
            self.turn_around()
            self.edge_bounce_ticks = EDGE_BOUNCE_FRAMES
        elif self.x >= max_x:
            self.x = max_x
            self.turn_around()
            self.edge_bounce_ticks = EDGE_BOUNCE_FRAMES

        if self.edge_bounce_ticks > 0:
            self.edge_bounce_ticks -= 1

    def turn_around(self, change_speed: bool = True) -> None:
        if change_speed:
            self.speed = self.random_speed()
        self.set_direction(-self.direction)

    def update_seek_behavior(self) -> None:
        if self.world is None or len(self.world.pets) < 2:
            return

        if self.seek_ticks > 0 and self.seek_target is not None and self.seek_target.is_alive:
            self.seek_ticks -= 1
            target_center = self.seek_target.x + self.seek_target.sprite_width / 2
            my_center = self.x + self.sprite_width / 2
            self.set_direction(1 if target_center > my_center else -1)
            return

        self.seek_target = None
        self.seek_countdown -= 1
        if self.seek_countdown > 0:
            return

        peers = [pet for pet in self.world.living_pets() if pet is not self]
        self.seek_countdown = random.randint(SEEK_MIN_FRAMES, SEEK_MAX_FRAMES)
        if peers and random.random() < 0.55:
            self.seek_target = random.choice(peers)
            self.seek_ticks = SEEK_DURATION_FRAMES

    def avoid_peer_overlap(self) -> None:
        if self.world is None:
            return

        for peer in self.world.living_pets():
            if peer is self or peer.is_dragging:
                continue

            if not self.overlaps(peer):
                continue

            my_center = self.x + self.sprite_width / 2
            peer_center = peer.x + peer.sprite_width / 2
            if my_center <= peer_center:
                self.x = peer.x - self.sprite_width - PET_GAP
                self.set_direction(-1)
            else:
                self.x = peer.x + peer.sprite_width + PET_GAP
                self.set_direction(1)
            self.seek_ticks = 0

    def check_for_meeting(self) -> None:
        if self.world is None or self.meet_ticks > 0:
            return

        for peer in self.world.living_pets():
            if peer is self or peer.meet_ticks > 0 or peer.is_dragging:
                continue

            center_distance = abs(
                (self.x + self.sprite_width / 2) - (peer.x + peer.sprite_width / 2)
            )
            if center_distance <= max(self.sprite_width, peer.sprite_width) * 0.75:
                self.react_to_meeting(peer)
                break

    def react_to_meeting(self, peer: DesktopPet) -> None:
        self.meet_ticks = MEET_REACTION_FRAMES
        peer.meet_ticks = MEET_REACTION_FRAMES
        self.seek_ticks = 0
        peer.seek_ticks = 0
        self.set_mood("happy", HAPPY_FRAMES)
        peer.set_mood("happy", HAPPY_FRAMES)
        self.turn_around()
        peer.turn_around()

    def overlaps(self, peer: DesktopPet) -> bool:
        return (
            self.x < peer.x + peer.sprite_width + PET_GAP
            and self.x + self.sprite_width + PET_GAP > peer.x
            and abs(self.y - peer.y) < max(self.sprite_height, peer.sprite_height)
        )

    @property
    def is_alive(self) -> bool:
        return bool(self.window.winfo_exists())

    def start_idle(self) -> None:
        self.idle_ticks = self.profile.idle_pause_frames
        self.idle_sprite_index = random.randrange(max(1, len(self.profile.idle_sprites)))
        self.idle_cycles_since_interaction += 1
        if self.profile.idle_phrases and random.random() < self.profile.idle_phrase_chance:
            self.show_bubble(random.choice(self.profile.idle_phrases), duration_ms=1300)

    def set_mood(self, mood: str, ticks: int) -> None:
        self.mood = mood
        self.mood_ticks = ticks

    def tick_mood(self) -> None:
        if self.mood == "normal":
            return

        if self.mood_ticks > 0:
            self.mood_ticks -= 1

        if self.mood_ticks == 0:
            self.mood = "normal"

    def react_to_click(self) -> None:
        self.surprise_ticks = SURPRISE_FRAMES
        self.idle_ticks = 0
        self.idle_countdown = self.random_idle_countdown()
        self.idle_cycles_since_interaction = 0
        self.set_mood("happy", HAPPY_FRAMES)
        self.show_bubble(f"opening {self.profile.name}...")
        self.draw()
        self.activate_pet_app()

    def activate_pet_app(self) -> None:
        if bring_window_to_front(self.profile.window_title_keywords):
            return

        if launch_first_available(configured_launch_candidates(self.profile)):
            return

        self.show_bubble(f"configure {self.profile.name}")
        self.window.update_idletasks()
        messagebox.showinfo(
            APP_NAME,
            (
                f"I could not find {self.profile.name}. Use Configure "
                f"{self.profile.name} launch from the pet menu, then test again."
            ),
        )

    def test_app_launch(self) -> None:
        if launch_first_available(configured_launch_candidates(self.profile)):
            self.set_mood("happy", HAPPY_FRAMES)
            self.show_bubble("launch tested")
            self.draw()
            return

        self.show_bubble("launch failed")
        messagebox.showinfo(
            APP_NAME,
            f"I could not launch {self.profile.name}. Check the saved launch setting.",
        )

    def configure_launch_target(self) -> None:
        if self.profile.key == "gemini":
            current_url = settings_string("gemini_url")
            url = simpledialog.askstring(
                APP_NAME,
                "Gemini URL",
                initialvalue=current_url,
                parent=self.window,
            )
            if url is None:
                return

            url = url.strip()
            if not url:
                messagebox.showinfo(APP_NAME, "Gemini URL was not changed.")
                return

            update_setting("gemini_url", url)
            self.show_bubble("Gemini URL saved")
            return

        current_path = settings_app_path(self.profile.key)
        initial_dir = str(Path(current_path).parent) if current_path else str(PROJECT_DIR)
        chosen_path = filedialog.askopenfilename(
            parent=self.window,
            title=f"Choose {self.profile.name} app",
            initialdir=initial_dir,
            initialfile=Path(current_path).name if current_path else "",
            filetypes=(("Applications", "*.exe"), ("All files", "*.*")),
        )
        if not chosen_path:
            return

        update_app_path(self.profile.key, chosen_path)
        self.show_bubble(f"{self.profile.name} path saved")

    def run(self) -> None:
        self.window.mainloop()


def bring_window_to_front(title_keywords: tuple[str, ...]) -> bool:
    if os.name != "nt":
        return False

    user32 = ctypes.windll.user32
    matches: list[int] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def enum_window(hwnd: int, _lparam: int) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True

        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True

        buffer = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buffer, length + 1)
        title = buffer.value.lower()
        if all(keyword.lower() in title for keyword in title_keywords):
            matches.append(hwnd)
            return False

        return True

    user32.EnumWindows(enum_window, 0)
    if not matches:
        return False

    hwnd = matches[0]
    user32.ShowWindow(hwnd, SW_RESTORE)
    user32.SetForegroundWindow(hwnd)
    return True


def configured_launch_candidates(profile: PetProfile) -> tuple[str, ...]:
    if profile.key == "gemini":
        return (settings_string("gemini_url"), *profile.launch_candidates)

    return (settings_app_path(profile.key), *profile.launch_candidates)


def launch_first_available(candidates: tuple[str, ...]) -> bool:
    for candidate in candidates:
        if not candidate:
            continue
        expanded = os.path.expandvars(candidate)
        if not expanded or expanded.startswith("%"):
            continue
        if expanded.startswith(("http://", "https://")):
            open_url_in_chrome(expanded)
            return True

        if expanded.endswith(":"):
            try:
                os.startfile(expanded)
            except OSError:
                continue
            return True

        path = Path(expanded)
        if path.is_file():
            subprocess.Popen([str(path)])
            return True

    return False


def open_url_in_chrome(url: str) -> None:
    chrome_paths = (
        "%PROGRAMFILES%\\Google\\Chrome\\Application\\chrome.exe",
        "%PROGRAMFILES(X86)%\\Google\\Chrome\\Application\\chrome.exe",
        "%LOCALAPPDATA%\\Google\\Chrome\\Application\\chrome.exe",
    )

    for candidate in chrome_paths:
        path = Path(os.path.expandvars(candidate))
        if path.is_file():
            subprocess.Popen([str(path), url])
            return

    try:
        subprocess.Popen(["chrome", url])
        return
    except OSError:
        pass

    webbrowser.open(url)


def open_project_folder() -> None:
    if os.name == "nt":
        os.startfile(PROJECT_DIR)
        return

    try:
        subprocess.Popen(["xdg-open", str(PROJECT_DIR)])
    except OSError:
        webbrowser.open(PROJECT_DIR.as_uri())


def open_terminal_here() -> None:
    if os.name == "nt":
        if launch_terminal_candidate(("wt", "-d", str(PROJECT_DIR))):
            return
        subprocess.Popen(["powershell", "-NoExit"], cwd=PROJECT_DIR)
        return

    try:
        subprocess.Popen(["x-terminal-emulator"], cwd=PROJECT_DIR)
    except OSError:
        open_project_folder()


def launch_terminal_candidate(args: tuple[str, ...]) -> bool:
    try:
        subprocess.Popen(list(args), cwd=PROJECT_DIR)
    except OSError:
        return False
    return True


def quick_prompts_for(profile: PetProfile) -> tuple[tuple[str, str], ...]:
    common = (
        ("Explain current task", "Explain what I am working on and suggest the next small step."),
        ("Brainstorm ideas", "Give me a few creative but practical ideas for improving this project."),
    )

    if profile.key == "claude":
        return (
            ("Ask Claude to plan", "Help me plan this feature carefully before I code it."),
            ("Ask Claude to polish text", "Rewrite this text to be clearer, warmer, and more natural."),
            *common,
        )

    if profile.key == "codex":
        return (
            ("Ask Codex to inspect", "Inspect this project and point out the next best code improvement."),
            ("Ask Codex to implement", "Implement the next small feature with focused, low-risk changes."),
            *common,
        )

    if profile.key == "gemini":
        return (
            ("Ask Gemini to compare", "Compare a few approaches and recommend the most practical one."),
            ("Ask Gemini to research", "Research this idea and summarize the most useful findings."),
            *common,
        )

    return common


def startup_folder() -> Path:
    appdata = os.environ.get("APPDATA")
    if not appdata:
        return Path.home()

    return (
        Path(appdata)
        / "Microsoft"
        / "Windows"
        / "Start Menu"
        / "Programs"
        / "Startup"
    )


def startup_cmd_path() -> Path:
    return startup_folder() / STARTUP_CMD_NAME


def startup_python_path() -> Path:
    executable = Path(sys.executable)
    pythonw = executable.with_name("pythonw.exe")
    return pythonw if pythonw.is_file() else executable


def startup_is_enabled() -> bool:
    return startup_cmd_path().is_file()


def enable_startup_command(pet_arg: str) -> Path:
    target = startup_cmd_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    script = PROJECT_DIR / "little_ai_desktop.py"
    python_path = startup_python_path()
    target.write_text(
        "\n".join(
            (
                "@echo off",
                f'cd /d "{PROJECT_DIR}"',
                f'start "" "{python_path}" "{script}" --pet {pet_arg}',
                "",
            )
        ),
        encoding="utf-8",
    )
    return target


def disable_startup_command() -> None:
    target = startup_cmd_path()
    if target.exists():
        target.unlink()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a tiny AI desktop pet.")
    parser.add_argument(
        "--pet",
        default=None,
        help=(
            "Pet to start with. Use one key like 'claude', multiple keys like "
            "'claude,codex', or 'all'. Defaults to settings.json default_pets."
        ),
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Start every available pet.",
    )
    parser.add_argument(
        "--dev",
        action="store_true",
        help="Enable development logs and small debug bubbles.",
    )
    return parser.parse_args()


def default_pet_arg() -> str:
    default_pets = SETTINGS.get("default_pets", DEFAULT_SETTINGS["default_pets"])
    if isinstance(default_pets, str):
        return default_pets
    if isinstance(default_pets, list):
        keys = [str(key).strip().lower() for key in default_pets if str(key).strip()]
        if keys:
            return ",".join(keys)
    return ",".join(DEFAULT_SETTINGS["default_pets"])


def selected_profiles(pet_arg: str) -> list[PetProfile]:
    requested_keys = tuple(key.strip().lower() for key in pet_arg.split(",") if key.strip())
    if requested_keys == ("all",):
        return list(PET_PROFILES.values())

    unknown_keys = [key for key in requested_keys if key not in PET_PROFILES]
    if unknown_keys:
        known = ", ".join((*PET_PROFILES.keys(), "all"))
        raise SystemExit(f"Unknown pet: {', '.join(unknown_keys)}. Choose from: {known}")

    return [PET_PROFILES[key] for key in requested_keys] or [CLAUDE_PROFILE]


class TrayController:
    def __init__(self, world: PetWorld) -> None:
        self.world = world
        self.commands: queue.SimpleQueue[str] = queue.SimpleQueue()
        self.icon = None
        self.thread: threading.Thread | None = None

    def start(self) -> None:
        try:
            import pystray
            from PIL import Image, ImageDraw
        except ImportError:
            debug_log("tray disabled: install pystray and pillow to enable it")
            return

        def enqueue(command: str):
            def handler(_icon, _item) -> None:
                self.commands.put(command)

            return handler

        separator = getattr(pystray.Menu, "SEPARATOR", pystray.MenuItem("", None, enabled=False))
        menu = pystray.Menu(
            pystray.MenuItem("Show all pets", enqueue("show")),
            pystray.MenuItem("Hide all pets", enqueue("hide")),
            separator,
            pystray.MenuItem("Enable startup", enqueue("enable_startup")),
            pystray.MenuItem("Disable startup", enqueue("disable_startup")),
            separator,
            pystray.MenuItem("Quit", enqueue("quit")),
        )
        self.icon = pystray.Icon(APP_NAME, self.create_icon_image(Image, ImageDraw), APP_NAME, menu)

        if hasattr(self.icon, "run_detached"):
            self.icon.run_detached()
        else:
            self.thread = threading.Thread(target=self.icon.run, daemon=True)
            self.thread.start()

        debug_log("tray icon started")
        self.world.root.after(150, self.poll_commands)

    def create_icon_image(self, image_module, image_draw_module):
        icon_path = PROJECT_DIR / "assets" / "ai_pet.ico"
        if icon_path.is_file():
            return image_module.open(icon_path)

        image = image_module.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = image_draw_module.Draw(image)
        draw.rounded_rectangle((10, 14, 54, 48), radius=8, fill=(237, 112, 79, 255))
        draw.rectangle((21, 25, 27, 31), fill=(13, 13, 13, 255))
        draw.rectangle((37, 25, 43, 31), fill=(13, 13, 13, 255))
        draw.rectangle((20, 49, 26, 56), fill=(237, 112, 79, 255))
        draw.rectangle((38, 49, 44, 56), fill=(237, 112, 79, 255))
        return image

    def poll_commands(self) -> None:
        while True:
            try:
                command = self.commands.get_nowait()
            except queue.Empty:
                break

            if command == "show":
                self.world.show_all()
            elif command == "hide":
                self.world.hide_all()
            elif command == "enable_startup":
                self.world.enable_startup()
            elif command == "disable_startup":
                self.world.disable_startup()
            elif command == "quit":
                self.stop()
                self.world.root.quit()
                return

        if self.world.root.winfo_exists():
            self.world.root.after(150, self.poll_commands)

    def stop(self) -> None:
        if self.icon is not None:
            self.icon.stop()
            self.icon = None


class PetWorld:
    def __init__(self, root: tk.Tk, startup_pet_arg: str) -> None:
        self.root = root
        self.startup_pet_arg = startup_pet_arg
        self.pets: list[DesktopPet] = []
        self.tray: TrayController | None = None

    def living_pets(self) -> list[DesktopPet]:
        pets = []
        for pet in self.pets:
            try:
                if pet.is_alive:
                    pets.append(pet)
            except tk.TclError:
                continue
        return pets

    def gather(self) -> None:
        pets = self.living_pets()
        if not pets:
            return

        work_area = pets[0].work_area
        total_width = sum(pet.sprite_width for pet in pets) + PET_GAP * (len(pets) - 1)
        start_x = max(work_area.left + 20, work_area.left + (work_area.width - total_width) // 2)
        for index, pet in enumerate(pets):
            pet.work_area = work_area
            pet.x = start_x + sum(prev.sprite_width + PET_GAP for prev in pets[:index])
            pet.y = work_area.bottom - pet.sprite_height
            pet.speed = pet.random_speed()
            pet.set_direction(1 if index % 2 == 0 else -1)
            pet.meet_ticks = MEET_REACTION_FRAMES
            pet.seek_ticks = 0
            pet.follow_cursor = False
            pet.set_mood("happy", HAPPY_FRAMES)
            pet.draw()
            pet.place_window()

    def scatter(self) -> None:
        pets = self.living_pets()
        if not pets:
            return

        work_area = pets[0].work_area
        slot_width = max(1, work_area.width // (len(pets) + 1))
        for index, pet in enumerate(pets, start=1):
            pet.work_area = work_area
            target_x = work_area.left + slot_width * index
            pet.x = min(max(work_area.left + 20, target_x), work_area.right - pet.sprite_width - 20)
            pet.y = work_area.bottom - pet.sprite_height
            pet.speed = pet.random_speed()
            pet.set_direction(1 if index % 2 else -1)
            pet.meet_ticks = 0
            pet.seek_ticks = 0
            pet.follow_cursor = False
            pet.idle_ticks = 0
            pet.idle_countdown = pet.random_idle_countdown()
            pet.set_mood("excited", EXCITED_FRAMES)
            pet.draw()
            pet.place_window()

    def show_all(self) -> None:
        debug_log("show all pets")
        for pet in self.living_pets():
            pet.window.deiconify()
            pet.draw()
            pet.place_window()

    def hide_all(self) -> None:
        debug_log("hide all pets")
        for pet in self.living_pets():
            pet.hide_bubble()
            pet.window.withdraw()

    def enable_startup(self) -> None:
        if os.name != "nt":
            return

        enable_startup_command(self.startup_pet_arg)
        update_setting("startup_enabled", True)
        debug_log(f"startup enabled for --pet {self.startup_pet_arg}")
        for pet in self.living_pets():
            pet.show_bubble("startup enabled")
            pet.build_menu()

    def disable_startup(self) -> None:
        if os.name != "nt":
            return

        disable_startup_command()
        update_setting("startup_enabled", False)
        debug_log("startup disabled")
        for pet in self.living_pets():
            pet.show_bubble("startup disabled")
            pet.build_menu()


def run_pets(profiles: list[PetProfile], startup_pet_arg: str) -> None:
    root = tk.Tk()
    world = PetWorld(root, startup_pet_arg)
    pets = [
        DesktopPet(root, profiles[0], world=world, start_index=0, total_pets=len(profiles))
    ]

    for index, profile in enumerate(profiles[1:], start=1):
        pets.append(
            DesktopPet(
                tk.Toplevel(root),
                profile,
                world=world,
                start_index=index,
                total_pets=len(profiles),
            )
        )

    world.pets = pets
    if DEV_MODE:
        debug_log(
            "started pets: "
            + ", ".join(pet.profile.key for pet in pets)
            + f"; settings={SETTINGS_PATH}"
        )
        for pet in pets:
            pet.show_bubble("dev mode")
    world.tray = TrayController(world)
    world.tray.start()
    try:
        root.mainloop()
    finally:
        if world.tray is not None:
            world.tray.stop()


if __name__ == "__main__":
    args = parse_args()
    DEV_MODE = args.dev
    requested_pet_arg = "all" if args.all else args.pet or default_pet_arg()
    startup_arg = "all" if requested_pet_arg == "all" else requested_pet_arg
    profiles = (
        list(PET_PROFILES.values())
        if requested_pet_arg == "all"
        else selected_profiles(requested_pet_arg)
    )
    if os.name == "nt":
        if settings_bool("startup_enabled"):
            enable_startup_command(startup_arg)
        else:
            disable_startup_command()
    run_pets(profiles, startup_arg)
