from __future__ import annotations

import argparse
import ctypes
import os
import random
import subprocess
import sys
import tkinter as tk
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox


PROJECT_DIR = Path(__file__).resolve().parent
APP_NAME = "AI PET"
STARTUP_CMD_NAME = f"{APP_NAME}.cmd"
TRANSPARENT_COLOR = "#00ff01"
FRAME_MS = 90
SCREEN_MARGIN_BOTTOM = 58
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
    surprised_sprite: PixelSprite
    dragged_sprite: PixelSprite
    idle_sprites: tuple[PixelSprite, ...]
    mood_sprites: dict[str, PixelSprite]
    idle_phrases: tuple[str, ...]
    window_title_keywords: tuple[str, ...]
    launch_candidates: tuple[str, ...]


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

CLAUDE_PROFILE = PetProfile(
    key="claude",
    name="Claude",
    sprite=CLAUDE_SPRITE,
    surprised_sprite=CLAUDE_SURPRISED_SPRITE,
    dragged_sprite=CLAUDE_DRAGGED_SPRITE,
    idle_sprites=(CLAUDE_IDLE_SPRITE,),
    mood_sprites={
        "happy": CLAUDE_SURPRISED_SPRITE,
        "excited": CLAUDE_DRAGGED_SPRITE,
        "sleepy": CLAUDE_IDLE_SPRITE,
    },
    idle_phrases=("thinking...", "hmm.", "ready.", "still here."),
    window_title_keywords=("claude",),
    launch_candidates=(
        "%CLAUDE_APP_PATH%",
        "%LOCALAPPDATA%\\Programs\\Claude\\Claude.exe",
        "%LOCALAPPDATA%\\AnthropicClaude\\Claude.exe",
        "%PROGRAMFILES%\\Claude\\Claude.exe",
        "%PROGRAMFILES(X86)%\\Claude\\Claude.exe",
        "claude:",
    ),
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

CODEX_PROFILE = PetProfile(
    key="codex",
    name="Codex",
    sprite=CODEX_SPRITE,
    surprised_sprite=CODEX_SURPRISED_SPRITE,
    dragged_sprite=CODEX_DRAGGED_SPRITE,
    idle_sprites=(CODEX_IDLE_SPRITE,),
    mood_sprites={
        "happy": CODEX_SURPRISED_SPRITE,
        "excited": CODEX_DRAGGED_SPRITE,
        "sleepy": CODEX_IDLE_SPRITE,
    },
    idle_phrases=("build?", "checking...", "ready.", ">_"),
    window_title_keywords=("codex",),
    launch_candidates=(
        "%CODEX_APP_PATH%",
        "%LOCALAPPDATA%\\Programs\\Codex\\Codex.exe",
        "%LOCALAPPDATA%\\OpenAI\\Codex\\Codex.exe",
        "%PROGRAMFILES%\\Codex\\Codex.exe",
        "%PROGRAMFILES(X86)%\\Codex\\Codex.exe",
    ),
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

GEMINI_PROFILE = PetProfile(
    key="gemini",
    name="Gemini",
    sprite=GEMINI_SPRITE,
    surprised_sprite=GEMINI_SURPRISED_SPRITE,
    dragged_sprite=GEMINI_DRAGGED_SPRITE,
    idle_sprites=(GEMINI_IDLE_SPRITE,),
    mood_sprites={
        "happy": GEMINI_SURPRISED_SPRITE,
        "excited": GEMINI_DRAGGED_SPRITE,
        "sleepy": GEMINI_IDLE_SPRITE,
    },
    idle_phrases=("sparkle.", "thinking...", "ready.", "compare?"),
    window_title_keywords=("gemini",),
    launch_candidates=(
        "https://gemini.google.com/app",
    ),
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

        self.scale = 5
        self.profile = profile
        self.sprite = self.profile.sprite
        self.sprite_width = self.sprite.width * self.scale
        self.sprite_height = self.sprite.height * self.scale
        self.canvas = tk.Canvas(
            self.window,
            width=self.sprite_width,
            height=self.sprite_height + self.scale,
            bg=TRANSPARENT_COLOR,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()

        self.screen_width = self.window.winfo_screenwidth()
        self.screen_height = self.window.winfo_screenheight()
        if total_pets > 1:
            self.x = self.start_x_for_group(start_index)
        else:
            self.x = random.randint(20, max(21, self.screen_width - self.sprite_width - 20))
        self.y = self.screen_height - self.sprite_height - SCREEN_MARGIN_BOTTOM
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
        self.idle_countdown = random.randint(IDLE_MIN_FRAMES, IDLE_MAX_FRAMES)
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
        self.look_countdown = random.randint(LOOK_AROUND_MIN_FRAMES, LOOK_AROUND_MAX_FRAMES)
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
        available_width = max(1, self.screen_width - self.sprite_width - 20)
        return min(20 + start_index * spacing, available_width)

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
        return round(random.uniform(MIN_WALK_SPEED, MAX_WALK_SPEED), 2)

    def set_direction(self, direction: int) -> None:
        self.direction = 1 if direction >= 0 else -1
        self.dx = self.direction * self.speed

    def start_drag(self, event: tk.Event) -> None:
        self.is_dragging = True
        self.has_dragged = False
        self.drag_bubble_shown = False
        self.drag_offset_x = event.x
        self.drag_offset_y = event.y
        self.press_screen_x = self.window.winfo_pointerx()
        self.press_screen_y = self.window.winfo_pointery()

    def drag(self, event: tk.Event) -> None:
        distance_x = abs(self.window.winfo_pointerx() - self.press_screen_x)
        distance_y = abs(self.window.winfo_pointery() - self.press_screen_y)
        if max(distance_x, distance_y) < CLICK_DRAG_DISTANCE:
            return

        self.has_dragged = True
        if not self.drag_bubble_shown:
            self.show_bubble("woah!")
            self.drag_bubble_shown = True
        self.x = self.window.winfo_pointerx() - self.drag_offset_x
        self.y = self.window.winfo_pointery() - self.drag_offset_y
        self.draw()
        self.place_window()

    def stop_drag(self, _event: tk.Event) -> None:
        self.is_dragging = False
        if not self.has_dragged:
            self.react_to_click()
        else:
            self.idle_ticks = 0
            self.idle_countdown = random.randint(IDLE_MIN_FRAMES, IDLE_MAX_FRAMES)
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
        self.sprite_width = self.sprite.width * self.scale
        self.sprite_height = self.sprite.height * self.scale
        self.canvas.configure(width=self.sprite_width, height=self.sprite_height + self.scale)
        self.surprise_ticks = 0
        self.idle_countdown = random.randint(IDLE_MIN_FRAMES, IDLE_MAX_FRAMES)
        self.idle_ticks = 0
        self.mood = "normal"
        self.mood_ticks = 0
        self.idle_cycles_since_interaction = 0
        self.window.title(APP_NAME)
        self.build_menu()
        self.draw()
        self.place_window()

    def screen_bounds(self) -> tuple[int, int, int, int]:
        """Single-monitor bounds today; replace here later for multi-monitor work areas."""
        max_y = max(0, self.screen_height - self.sprite_height - SCREEN_MARGIN_BOTTOM)
        max_x = max(0, self.screen_width - self.sprite_width)
        return 0, 0, max_x, max_y

    def place_window(self) -> None:
        min_x, min_y, max_x, max_y = self.screen_bounds()
        self.x = min(max(self.x, min_x), max_x)
        self.y = min(max(self.y, 0), max_y)
        self.window.geometry(f"+{int(self.x)}+{int(self.y)}")
        if self.bubble.state() == "normal":
            self.place_bubble()

    def show_bubble(self, text: str, duration_ms: int = BUBBLE_HIDE_MS) -> None:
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
        x = min(max(0, x), max(0, self.screen_width - bubble_width))
        y = min(max(0, y), max(0, self.screen_height - bubble_height))
        self.bubble.geometry(f"+{x}+{y}")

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
                    self.idle_countdown = random.randint(IDLE_MIN_FRAMES, IDLE_MAX_FRAMES)
                    if self.idle_cycles_since_interaction >= 3:
                        self.set_mood("sleepy", SLEEPY_FRAMES)
                    if random.random() < 0.35:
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
                        self.x += self.dx

                self.avoid_peer_overlap()
                self.check_for_meeting()

                self.soft_bounce_from_edges()

                if self.frame % 55 == 0 and random.random() < 0.35:
                    self.turn_around()

            self.draw()
            self.place_window()

        if self.window.winfo_exists():
            self.window.after(FRAME_MS, self.tick)

    def draw(self) -> None:
        self.canvas.delete("all")
        if self.is_dragging and self.has_dragged:
            sprite = self.profile.dragged_sprite
        elif self.meet_ticks > 0:
            sprite = self.profile.surprised_sprite
        elif self.surprise_ticks > 0:
            sprite = self.profile.surprised_sprite
        elif self.idle_ticks > 0 and self.profile.idle_sprites:
            sprite = self.profile.idle_sprites[self.idle_sprite_index]
        elif self.mood != "normal" and self.mood in self.profile.mood_sprites:
            sprite = self.profile.mood_sprites[self.mood]
        else:
            sprite = self.profile.sprite

        if self.is_dragging and self.has_dragged:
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

        for row_index, row in enumerate(sprite.rows):
            for col_index, pixel in enumerate(row):
                color = sprite.palette.get(pixel)
                if color is None:
                    continue

                left = col_index * self.scale
                top = row_index * self.scale + y_bob
                self.canvas.create_rectangle(
                    left,
                    top,
                    left + self.scale,
                    top + self.scale,
                    fill=color,
                    outline=color,
                )

    def follow_pointer(self) -> None:
        pointer_x = self.window.winfo_pointerx()
        target_x = pointer_x - self.sprite_width / 2
        distance = target_x - self.x
        if abs(distance) <= FOLLOW_CURSOR_STOP_DISTANCE:
            return

        self.set_direction(1 if distance > 0 else -1)
        step = min(abs(distance), self.speed + 1.0)
        self.x += self.direction * step
        self.avoid_peer_overlap()
        self.soft_bounce_from_edges()

    def start_look_around(self) -> None:
        self.look_ticks = LOOK_AROUND_FRAMES
        self.look_countdown = random.randint(LOOK_AROUND_MIN_FRAMES, LOOK_AROUND_MAX_FRAMES)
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
        self.idle_ticks = IDLE_PAUSE_FRAMES
        self.idle_sprite_index = random.randrange(max(1, len(self.profile.idle_sprites)))
        self.idle_cycles_since_interaction += 1
        if self.profile.idle_phrases and random.random() < 0.45:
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
        self.idle_countdown = random.randint(IDLE_MIN_FRAMES, IDLE_MAX_FRAMES)
        self.idle_cycles_since_interaction = 0
        self.set_mood("happy", HAPPY_FRAMES)
        self.show_bubble(f"opening {self.profile.name}...")
        self.draw()
        self.activate_pet_app()

    def activate_pet_app(self) -> None:
        if bring_window_to_front(self.profile.window_title_keywords):
            return

        if launch_first_available(self.profile.launch_candidates):
            return

        self.show_bubble(f"set {self.profile.key.upper()}_APP_PATH?")
        self.window.update_idletasks()
        messagebox.showinfo(
            APP_NAME,
            (
                f"I could not find {self.profile.name}. Set "
                f"{self.profile.key.upper()}_APP_PATH to the app path, then restart this pet."
            ),
        )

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


def launch_first_available(candidates: tuple[str, ...]) -> bool:
    for candidate in candidates:
        expanded = os.path.expandvars(candidate)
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
        default="all",
        help=(
            "Pet to start with. Use one key like 'claude', multiple keys like "
            "'claude,codex', or 'all'."
        ),
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Start every available pet.",
    )
    return parser.parse_args()


def selected_profiles(pet_arg: str) -> list[PetProfile]:
    requested_keys = tuple(key.strip().lower() for key in pet_arg.split(",") if key.strip())
    if requested_keys == ("all",):
        return list(PET_PROFILES.values())

    unknown_keys = [key for key in requested_keys if key not in PET_PROFILES]
    if unknown_keys:
        known = ", ".join((*PET_PROFILES.keys(), "all"))
        raise SystemExit(f"Unknown pet: {', '.join(unknown_keys)}. Choose from: {known}")

    return [PET_PROFILES[key] for key in requested_keys] or [CLAUDE_PROFILE]


class PetWorld:
    def __init__(self, root: tk.Tk, startup_pet_arg: str) -> None:
        self.root = root
        self.startup_pet_arg = startup_pet_arg
        self.pets: list[DesktopPet] = []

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

        total_width = sum(pet.sprite_width for pet in pets) + PET_GAP * (len(pets) - 1)
        start_x = max(20, (pets[0].screen_width - total_width) // 2)
        for index, pet in enumerate(pets):
            pet.x = start_x + sum(prev.sprite_width + PET_GAP for prev in pets[:index])
            pet.y = pet.screen_height - pet.sprite_height - SCREEN_MARGIN_BOTTOM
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

        screen_width = pets[0].screen_width
        slot_width = max(1, screen_width // (len(pets) + 1))
        for index, pet in enumerate(pets, start=1):
            pet.x = min(max(20, slot_width * index), screen_width - pet.sprite_width - 20)
            pet.y = pet.screen_height - pet.sprite_height - SCREEN_MARGIN_BOTTOM
            pet.speed = pet.random_speed()
            pet.set_direction(1 if index % 2 else -1)
            pet.meet_ticks = 0
            pet.seek_ticks = 0
            pet.follow_cursor = False
            pet.idle_ticks = 0
            pet.idle_countdown = random.randint(IDLE_MIN_FRAMES, IDLE_MAX_FRAMES)
            pet.set_mood("excited", EXCITED_FRAMES)
            pet.draw()
            pet.place_window()

    def enable_startup(self) -> None:
        if os.name != "nt":
            return

        enable_startup_command(self.startup_pet_arg)
        for pet in self.living_pets():
            pet.show_bubble("startup enabled")
            pet.build_menu()

    def disable_startup(self) -> None:
        if os.name != "nt":
            return

        disable_startup_command()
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
    root.mainloop()


if __name__ == "__main__":
    args = parse_args()
    startup_arg = "all" if args.all or args.pet == "all" else args.pet
    run_pets(
        list(PET_PROFILES.values()) if args.all or args.pet == "all" else selected_profiles(args.pet),
        startup_arg,
    )
