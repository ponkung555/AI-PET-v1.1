# Patch Notes: AI PET v1.1

Release date: 2026-05-20  
Project: AI PET  
Platform target: Windows desktop  
Main file: `little_ai_desktop.py`

AI PET v1.1 builds on the v1.0 desktop pet app with settings, better app launch configuration, real multi-monitor support, optional tray controls, richer pet personalities, improved sprite animation, and a cleaner release workflow.

## Patch History

- Latest repo/page: [AI PET v1.1](https://github.com/ponkung555/AI-PET-v1.1)
- Previous repo/page: [AI PET v1.0](https://github.com/ponkung555/AI-PET-v1.0)
- Latest local notes: `PATCH_NOTES_AI_PET_v1.1.md`
- Previous local notes: `PATCH_NOTES_AI_PET_v1.0.md`

---

## Normal User Part

This section is for anyone who just wants to know what the app does.

### What AI PET Is

AI PET is a tiny desktop companion app. It places small pixel pets on your desktop, near the Windows taskbar. Each pet represents an AI assistant:

- Claude
- Codex
- Gemini

By default, opening AI PET now starts all pets at the same time.

### Main v1.1 Features

#### 1. Three AI Pets

AI PET includes three tiny characters:

- Claude: orange block-style pet inspired by the desktop pet reference.
- Codex: terminal-style pet with green prompt eyes.
- Gemini: blue/purple gem-style pet.

Each pet has its own shape, color identity, and reactions.

#### 2. Default Opens All Pets

Launching AI PET now opens every pet by default:

```powershell
python .\little_ai_desktop.py
```

The packaged desktop shortcut also opens the pets listed in `settings.json`.

You can still open only one pet:

```powershell
python .\little_ai_desktop.py --pet claude
python .\little_ai_desktop.py --pet codex
python .\little_ai_desktop.py --pet gemini
```

You can also manually choose a group:

```powershell
python .\little_ai_desktop.py --pet claude,codex
```

For development logs and small debug bubbles:

```powershell
python .\little_ai_desktop.py --dev
```

#### 3. Click To Open The AI

Clicking a pet makes it react and opens or focuses the matching AI.

- Claude opens or focuses Claude.
- Codex opens or focuses Codex.
- Gemini opens Gemini in Chrome at the URL configured in `settings.json`.

If Claude or Codex is already open but minimized, AI PET tries to restore and focus the window.
Each pet menu also includes `Configure ... launch...` and `Test app launch`.

#### 4. Drag Reactions

Pets can be dragged with the left mouse button.

While dragged, they change expression, like they are surprised, afraid, or excited. This makes the desktop feel less static and more playful.

#### 5. Idle Animations

Pets occasionally stop and idle.

Idle behavior includes:

- Multiple walking frames per pet.
- Direction-aware sprites that face the way they walk.
- Sleeping frames after long idle time.
- Happy frames that are distinct from surprised frames.
- Claude blinking and doing a tiny hop.
- Codex pausing with a prompt-like idle face and blinking cursor.
- Gemini shifting into a calmer sparkle frame with particle sparkles.
- Claude pauses more often and says more thoughtful lines.
- Codex moves faster and uses terminal-styled bubbles.
- Gemini sparkles, compares options, and drifts more gently.

These animations are intentionally simple so the app stays light.

#### 6. Mood System

Pets now have moods:

- Normal
- Happy
- Excited
- Sleepy

Mood changes happen naturally:

- Clicking a pet makes it happy.
- Dragging and releasing a pet makes it excited.
- Pets become sleepy after several idle pauses without interaction.
- The current mood appears at the top of the right-click menu.

#### 7. Pet Interactions

When multiple pets are running, they know about each other.

They can:

- Avoid overlapping.
- Sometimes walk toward another pet.
- Pause and react when they meet.
- Be gathered together.
- Be scattered across the screen.

The right-click menu includes:

- `Gather pets`
- `Scatter pets`

#### 8. Better Movement

Movement now feels more alive.

Pets can:

- Walk at random speeds.
- Pause and look around.
- Bounce softly from screen edges.
- Follow the cursor when enabled.
- Stay inside the active monitor work area.
- Respect taskbars on different monitors.

Right-click a pet and toggle:

```text
Follow cursor: On/Off
```

#### 9. Tiny Speech Bubbles

Pets now say small things in tiny speech bubbles.

Examples:

- On click: `opening Claude...`
- On drag: `woah!`
- On copied prompt: `copied prompt`
- On failed app launch: `set CLAUDE_APP_PATH?`
- During idle: pet-specific phrases like `one thought...`, `$ inspect`, or `option A/B?`

The bubbles auto-hide after a moment.

#### 10. Settings And Preferences

AI PET reads `settings.json` from the project folder. If the file is missing, the app creates it with safe defaults.

Current settings:

```json
{
  "default_pets": ["claude", "codex", "gemini"],
  "pet_scale": 5,
  "walking_speed_range": [1.1, 3.0],
  "bottom_taskbar_offset": 58,
  "bubbles_enabled": true,
  "startup_enabled": false,
  "gemini_url": "https://gemini.google.com/app",
  "CLAUDE_APP_PATH": "",
  "CODEX_APP_PATH": "",
  "app_paths": {
    "claude": "",
    "codex": ""
  }
}
```

`--pet` still overrides `default_pets` for that launch.

Claude and Codex paths can be saved from the pet menu with `Configure ... launch...`.
Gemini uses the same menu item to save its URL.

#### 11. Quick Action Menu

Right-clicking a pet opens a small action menu.

Common actions:

- Ask the pet's AI.
- Open the pet's AI.
- Test app launch.
- Configure app launch path or URL.
- Switch pet type.
- Copy quick prompt.
- Toggle follow cursor.
- Gather or scatter pets.
- Enable or disable startup.
- Quit one pet or quit all pets.

Codex also has developer-focused actions:

- Open project folder.
- Open terminal here.

#### 12. Copy Quick Prompt

Each pet has prompt shortcuts.

Examples:

- Claude: planning and text polish prompts.
- Codex: code inspection and implementation prompts.
- Gemini: comparison and research prompts.

Choosing a prompt copies it to your clipboard.

#### 13. Windows Startup Option

AI PET can be set to start when Windows signs in.

Right-click a pet and choose:

- `Enable startup`
- `Disable startup`

The startup option creates a small command file named:

```text
AI PET.cmd
```

in the Windows Startup folder.

You can also set `"startup_enabled": true` or `false` in `settings.json`.

#### 14. Optional Tray Icon

If `pystray` and Pillow are installed, AI PET adds a system tray icon.

Tray actions:

- `Show all pets`
- `Hide all pets`
- `Enable startup`
- `Disable startup`
- `Quit`

The tray dependency is optional. Without it, AI PET keeps using the pet right-click menus.

```powershell
python -m pip install pystray pillow
```

#### 15. Packaged Windows App

AI PET has been packaged into a Windows `.exe`.

Current packaged app:

```text
dist\AI PET.exe
```

A Desktop shortcut was also created:

```text
C:\Users\ASUS\Desktop\AI PET.lnk
```

#### 16. Lightweight Design

AI PET was designed to stay friendly for lower-spec PCs.

It avoids:

- Electron
- Browser windows for the pet UI
- Heavy image libraries
- Background AI model runtimes
- Sprite sheet dependencies

The pet UI uses Python's built-in `tkinter`.

---

## Developer Part

This section explains the implementation and project structure.

### Project Structure

Current important files:

```text
Little AI Desktop/
  little_ai_desktop.py
  README.md
  PATCH_NOTES_AI_PET_v1.0.md
  PATCH_NOTES_AI_PET_v1.1.md
  settings.json
  make_release.ps1
  .gitignore
  assets/
    ai_pet.ico
  dist/
    AI PET.exe
  prototypes/
    codex_avatar_prototype.svg
  scripts/
    build_exe.ps1
    create_icon.py
```

Main source:

```text
little_ai_desktop.py
```

Packaging scripts:

```text
scripts/create_icon.py
scripts/build_exe.ps1
```

Generated packaged app:

```text
dist/AI PET.exe
```

### Core Design Goals

The technical design follows these constraints:

- Pure Python source app.
- Standard library runtime only.
- Low RAM usage.
- No Electron.
- No webview.
- No external image package.
- No background network calls except opening Gemini URL in Chrome.
- One shared Tk event loop for multiple pets.
- Pixel sprites represented as text rows and palette dictionaries.

### Main Constants

The main behavior constants are defined near the top of `little_ai_desktop.py`.

Important constants include:

```python
APP_NAME = "AI PET"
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
MIN_WALK_SPEED = 1.1
MAX_WALK_SPEED = 3.0
BUBBLE_HIDE_MS = 1600
```

These values control animation timing, movement speed, mood duration, meeting reactions, bubble lifetime, and taskbar offset.

### Data Model

#### `PixelSprite`

`PixelSprite` stores tiny pixel art as text rows:

```python
@dataclass(frozen=True)
class PixelSprite:
    rows: tuple[str, ...]
    palette: dict[str, str]
```

Each character in a row maps to a color in `palette`.

Example concept:

```python
"...ooBooooooBoo..."
```

Here:

- `o` maps to orange.
- `B` maps to black.
- `.` is transparent because it has no palette entry.

This avoids image files for sprites and keeps editing simple.

#### `PetProfile`

`PetProfile` defines a pet:

```python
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
```

Each pet profile contains:

- Base sprite.
- Surprised/click sprite.
- Dragged sprite.
- Idle sprite list.
- Mood sprite mapping.
- Speech bubble idle phrases.
- Window title search keywords.
- Launch paths or URLs.

The app currently defines:

```python
CLAUDE_PROFILE
CODEX_PROFILE
GEMINI_PROFILE
```

and registers them in:

```python
PET_PROFILES
```

### Sprite System

Each pet has multiple sprite states.

Claude:

- `CLAUDE_SPRITE`
- `CLAUDE_SURPRISED_SPRITE`
- `CLAUDE_DRAGGED_SPRITE`
- `CLAUDE_IDLE_SPRITE`

Codex:

- `CODEX_SPRITE`
- `CODEX_SURPRISED_SPRITE`
- `CODEX_DRAGGED_SPRITE`
- `CODEX_IDLE_SPRITE`

Gemini:

- `GEMINI_SPRITE`
- `GEMINI_SURPRISED_SPRITE`
- `GEMINI_DRAGGED_SPRITE`
- `GEMINI_IDLE_SPRITE`

Rendering happens through `Canvas.create_rectangle`, one rectangle per pixel cell. There are no sprite images loaded at runtime.

### `DesktopPet` Class

`DesktopPet` is the main runtime object for each pet window.

Responsibilities:

- Owns one transparent `Tk` or `Toplevel` window.
- Owns one transparent canvas.
- Owns one speech bubble `Toplevel`.
- Tracks position, speed, direction, drag state, mood state, idle state, seek behavior, follow-cursor mode, and reaction timers.
- Draws the current sprite.
- Handles mouse events.
- Builds the right-click menu.
- Opens or focuses the matching AI app/site.

Important methods:

```python
create_bubble_window()
random_speed()
set_direction()
start_drag()
drag()
stop_drag()
show_menu()
build_menu()
add_quick_action_menu()
toggle_follow_cursor()
set_profile()
screen_bounds()
place_window()
show_bubble()
hide_bubble()
place_bubble()
tick()
draw()
follow_pointer()
start_look_around()
soft_bounce_from_edges()
turn_around()
update_seek_behavior()
avoid_peer_overlap()
check_for_meeting()
react_to_meeting()
overlaps()
start_idle()
set_mood()
tick_mood()
react_to_click()
activate_pet_app()
```

### Window Transparency

Each pet window uses:

```python
self.window.overrideredirect(True)
self.window.attributes("-topmost", True)
self.window.attributes("-transparentcolor", TRANSPARENT_COLOR)
```

The transparent color is:

```python
TRANSPARENT_COLOR = "#00ff01"
```

The canvas background uses the same transparent color.

### Animation Loop

Each pet uses Tk's timer:

```python
self.window.after(FRAME_MS, self.tick)
```

`FRAME_MS = 90`, so updates are intentionally modest rather than high-FPS.

The animation loop handles:

- Mood timer.
- Meeting reaction timer.
- Surprise timer.
- Idle timer.
- Follow cursor mode.
- Look-around pauses.
- Seeking another pet.
- Normal walking.
- Overlap avoidance.
- Edge bounce.
- Redraw and reposition.

### Movement System

Movement is based on:

```python
self.direction
self.speed
self.dx
```

Speed is randomized using:

```python
random.uniform(MIN_WALK_SPEED, MAX_WALK_SPEED)
```

Pets can:

- Walk at different speeds.
- Reverse direction.
- Pause and look around.
- Bounce at edges.
- Follow cursor horizontally.
- Seek another pet briefly.

`screen_bounds()` currently returns primary-display bounds with a taskbar offset. It is intentionally isolated so later multi-monitor support can replace this method.

### Interaction System

#### Drag

Mouse drag behavior is split into:

- Press
- Motion
- Release

The app uses:

```python
CLICK_DRAG_DISTANCE = 6
```

This prevents a tiny accidental mouse movement from turning a click into a drag.

During drag:

- Pet uses `dragged_sprite`.
- Bubble shows `woah!`.
- On release, mood becomes `excited`.

#### Click

Clicking calls:

```python
react_to_click()
```

This:

- Sets surprise timer.
- Resets idle timer.
- Sets mood to happy.
- Shows `opening <name>...`.
- Calls `activate_pet_app()`.

### Mood System

Moods:

```text
normal
happy
excited
sleepy
```

Mood state is tracked by:

```python
self.mood
self.mood_ticks
```

`tick_mood()` decrements the mood timer and returns to `normal` when complete.

Mood transitions:

- Click -> `happy`
- Drag release -> `excited`
- Several idle cycles -> `sleepy`
- Meeting another pet -> `happy`
- Scatter -> `excited`

### Idle System

Idle timing uses:

```python
self.idle_countdown
self.idle_ticks
self.idle_sprite_index
self.idle_cycles_since_interaction
```

When countdown reaches zero:

```python
start_idle()
```

Idle can:

- Pause movement.
- Show an idle sprite.
- Occasionally show a phrase bubble.
- Increase the idle cycle count.
- Eventually trigger sleepy mood.

### PetWorld

`PetWorld` manages group behavior.

```python
class PetWorld:
    def __init__(self, root: tk.Tk, startup_pet_arg: str) -> None:
        self.root = root
        self.startup_pet_arg = startup_pet_arg
        self.pets: list[DesktopPet] = []
```

Responsibilities:

- Track all pets.
- Return living pets.
- Gather pets.
- Scatter pets.
- Enable startup.
- Disable startup.

Important methods:

```python
living_pets()
gather()
scatter()
enable_startup()
disable_startup()
```

### Multi-Pet Runtime

`run_pets()` creates one root Tk window and uses `Toplevel` for extra pets:

```python
root = tk.Tk()
DesktopPet(root, ...)
DesktopPet(tk.Toplevel(root), ...)
```

This keeps all pets inside one process and one Tk event loop.

Default launch now resolves to all profiles:

```python
--pet all
```

### Command-Line Interface

The CLI is handled by:

```python
parse_args()
selected_profiles()
run_pets()
```

Supported examples:

```powershell
python .\little_ai_desktop.py
python .\little_ai_desktop.py --all
python .\little_ai_desktop.py --pet claude
python .\little_ai_desktop.py --pet claude,codex,gemini
```

Current default:

```python
--pet all
```

### App Launch And Focus

#### Window Focus

`bring_window_to_front()` uses Windows APIs via `ctypes`:

- `EnumWindows`
- `IsWindowVisible`
- `GetWindowTextLengthW`
- `GetWindowTextW`
- `ShowWindow`
- `SetForegroundWindow`

It searches visible windows by title keywords.

Claude:

```python
window_title_keywords=("claude",)
```

Codex:

```python
window_title_keywords=("codex",)
```

Gemini:

```python
window_title_keywords=("gemini",)
```

#### Launch Candidates

`launch_first_available()` checks:

- URL candidates.
- Protocol candidates like `claude:`.
- File path candidates such as `%LOCALAPPDATA%`.

Gemini uses:

```python
"https://gemini.google.com/app"
```

URL opening prefers Chrome:

```python
open_url_in_chrome()
```

and falls back to:

```python
webbrowser.open(url)
```

### Quick Actions

`add_quick_action_menu()` builds app-specific actions.

Common:

- Ask AI
- Open AI
- Copy quick prompt

Codex-only:

- Open project folder
- Open terminal here

The helpers are:

```python
open_project_folder()
open_terminal_here()
launch_terminal_candidate()
quick_prompts_for()
```

### Clipboard Prompt Copy

Prompt copy uses Tk clipboard APIs:

```python
self.window.clipboard_clear()
self.window.clipboard_append(prompt)
```

No clipboard dependency is needed.

### Speech Bubbles

Each pet owns a small bubble window:

```python
self.bubble = self.create_bubble_window()
self.bubble_label = tk.Label(...)
```

Bubbles:

- Are transparent around the label.
- Stay on top.
- Follow pet position.
- Auto-hide through `after()`.

Important methods:

```python
show_bubble()
hide_bubble()
place_bubble()
```

Bubble text is capped by:

```python
BUBBLE_MAX_CHARS = 32
```

### Startup Support

Startup helpers:

```python
startup_folder()
startup_cmd_path()
startup_python_path()
startup_is_enabled()
enable_startup_command()
disable_startup_command()
```

AI PET creates:

```text
AI PET.cmd
```

inside:

```text
%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
```

The startup command uses `pythonw.exe` when available to avoid a console window.

### Packaging

Packaging uses PyInstaller as a build tool. The runtime app remains standard-library only.

Build script:

```text
scripts/build_exe.ps1
```

Release script:

```text
make_release.ps1
```

`make_release.ps1` cleans old build artifacts, checks the Python source, and rebuilds the release executable.

The packaged app uses PyInstaller `--windowed`, so release builds open without a console window.

The core build command:

```powershell
python -m PyInstaller `
  --noconfirm `
  --clean `
  --onefile `
  --windowed `
  --name "AI PET" `
  --icon ".\assets\ai_pet.ico" `
  ".\little_ai_desktop.py"
```

Output:

```text
dist\AI PET.exe
```

Current executable size is about 11.9 MB.

### Icon Generation

The icon is generated by:

```text
scripts/create_icon.py
```

This script uses only standard library modules:

- `struct`
- `zlib`
- `pathlib`

It manually writes PNG data and packages multiple PNG sizes into an `.ico` file.

Current icon:

```text
assets\ai_pet.ico
```

### Desktop Shortcut

A Windows shortcut was created at:

```text
C:\Users\ASUS\Desktop\AI PET.lnk
```

It points to:

```text
C:\Users\ASUS\Documents\Little AI Desktop\dist\AI PET.exe
```

### Git / Generated Files Notes

`.gitignore` ignores:

```text
__pycache__/
*.py[cod]
.venv/
venv/
env/
.idea/
.vscode/
.codex_tmp/
build/
dist/
*.spec
```

Decision: `dist/` is generated release output and is ignored going forward. Rebuild it with `make_release.ps1`.

Older generated artifacts were cleaned before publishing:

```text
assets\little_ai_desktop.ico
dist\Little AI Desktop.exe
Little AI Desktop.spec
AI PET.spec
```

The `.spec` files are ignored by `.gitignore`, and only the current `AI PET.exe` is intended for release.

### Verification Performed

During development, these checks were run repeatedly:

```powershell
python -m py_compile .\little_ai_desktop.py
python .\little_ai_desktop.py --help
```

Smoke tests also created pets in Tk without leaving them running, including:

- All-pet startup.
- Idle frame rendering.
- Mood frame rendering.
- Drag frame rendering.
- Gather/scatter behavior.
- Movement behavior.
- Bubble behavior.
- Quick action menu creation.
- Startup command creation/removal in a temporary `APPDATA`.

Packaging verification:

```powershell
python -m PyInstaller --version
.\scripts\build_exe.ps1
```

PyInstaller version used:

```text
6.20.0
```

---

## Known Limitations In v1.1

1. Multi-monitor support uses Windows work areas.

   Pets now stay on the monitor they are dragged to and avoid taskbar-covered areas. More advanced per-monitor persistence can still be added later.

2. Tray icon depends on optional packages.

   The app uses `pystray` and Pillow only when they are installed. Right-click pet menus remain the dependency-free fallback.

3. Runtime settings are still file-edited.

   `settings.json` now exists, but there is not yet an in-app settings window.

4. App launch/focus can depend on Windows behavior.

   `SetForegroundWindow` can be affected by OS focus rules.

5. Pet collision behavior is intentionally simple.

   It uses lightweight overlap checks, not a physics engine.

6. Desktop startup is command-file based.

   This keeps dependencies low, but it is less polished than a proper installer.

7. Sprite editing is code-based.

   Pixel art lives in Python tuples, not external sprite files.

---

## v1.1 Completed Work And Future Ideas

### Completed: Settings And Preferences

Added a `settings.json` file for:

- Default pets.
- Pet scale.
- Walking speed range.
- Bottom taskbar offset.
- Bubble on/off.
- Startup on/off.
- Gemini URL.
- Claude/Codex app paths.

### Completed: Cleanup And Release Mode

Added clearer dev/release separation:

- `--dev` mode with debug bubbles and logs.
- Release builds use PyInstaller `--windowed` to avoid a console.
- `make_release.ps1` cleans old build artifacts and rebuilds the app.
- `dist/` is treated as generated output and ignored going forward.

### Completed: Real Multi-Monitor Support

Improved `screen_bounds()` so pets can:

- Stay on the monitor they are dragged to.
- Respect taskbars on different monitors.
- Avoid disappearing on unusual display layouts.

Possible approaches:

- Windows API through `ctypes`.
- Optional dependency such as `screeninfo`.

### Completed: Tray Icon

Added an optional system tray icon with:

- Show all pets.
- Hide all pets.
- Enable startup.
- Disable startup.
- Quit.

Likely dependency:

```text
pystray
```

This should remain optional because AI PET has stayed dependency-light so far.

### Completed: Better Sprite And Animation System

Improved animation while keeping memory low:

- Multiple walking frames per pet.
- Direction-aware sprites.
- Sleeping frames.
- Happy frames that are not reused from surprised frames.
- Gemini sparkle particles.
- Codex cursor blink.
- Claude tiny hop.

### Completed: Pet Personalities

Gave each pet more unique behavior:

- Claude pauses more often and says thoughtful phrases.
- Codex moves faster and uses terminal-like bubbles.
- Gemini sparkles, compares, and drifts more gently.

### Completed: Better App Integration

Added configurable app launch paths:

- Save `CLAUDE_APP_PATH`.
- Save `CODEX_APP_PATH`.
- Configure Gemini URL.
- Add "Test app launch" menu item.

### Future Candidate: Mini Installer

Add an installer-like setup script:

- Build exe.
- Create Desktop shortcut.
- Optionally enable startup.
- Remove old app names and old artifacts.

### Future Candidate: Hide / Sleep Mode

Useful menu actions:

- Hide this pet.
- Hide all pets.
- Sleep for 30 minutes.
- Wake all pets.
- Quiet mode with no bubbles.

### Future Candidate: Save Pet Positions

Remember:

- Last pet positions.
- Follow mode state.
- Last selected pets.
- Whether pets were gathered or scattered.

This probably belongs with `settings.json`.

---

## v1.1 Summary

AI PET v1.1 turns the original "tiny Claude walking on the desktop" idea into a more configurable and release-ready Windows desktop companion app with three AI pets.

It includes:

- Claude, Codex, and Gemini pets.
- Settings file support.
- Configurable app launch paths and Gemini URL.
- Real multi-monitor support.
- Optional tray icon.
- Pet personalities.
- Better sprite animation.
- Dev/release mode separation.
- Click-to-open behavior.
- Drag reactions.
- Idle animations.
- Mood system.
- Pet interactions.
- Better movement.
- Follow cursor mode.
- Speech bubbles.
- Quick action menu.
- Clipboard prompt shortcuts.
- Windows startup option.
- PyInstaller packaging.
- Desktop shortcut.

The app remains intentionally lightweight, using Tkinter and standard-library Python for core runtime behavior. Optional tray support uses `pystray` and Pillow when installed.
