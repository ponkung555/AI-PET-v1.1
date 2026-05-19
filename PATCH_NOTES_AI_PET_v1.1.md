# Patch Notes: AI PET v1.1

Release date: 2026-05-20  
Project: AI PET  
Platform target: Windows desktop  
Main file: `little_ai_desktop.py`

AI PET v1.1 continues the v1.0 desktop companion idea and turns it into a more configurable, more release-ready, and more expressive app.

The core idea is still simple:

- Tiny pixel pets live on the Windows desktop.
- Each pet represents an AI assistant.
- Pets can move, idle, react, open their matching AI, and sit above the taskbar.

v1.1 focuses on polish:

- Real settings.
- Better app launch configuration.
- Real multi-monitor support.
- Optional system tray control.
- More pet personality.
- Better sprite animation.
- Cleaner release building.

Previous release repo/page: [AI PET v1.0](https://github.com/ponkung555/AI-PET-v1.0)  
Previous local patch notes: `PATCH_NOTES_AI_PET_v1.0.md`

---

## Normal User Part

This section is for anyone who wants to know what changed without reading the code.

### What AI PET Is

AI PET is a small Windows desktop companion app. It places tiny pixel pets on your desktop, near the taskbar. Each pet represents an AI assistant:

- Claude
- Codex
- Gemini

Opening AI PET starts the pets listed in `settings.json`.

You can still manually choose pets:

```powershell
python .\little_ai_desktop.py --pet claude
python .\little_ai_desktop.py --pet codex
python .\little_ai_desktop.py --pet gemini
python .\little_ai_desktop.py --pet claude,codex
```

### Main v1.1 Features

#### 1. Settings And Preferences

v1.1 adds a real settings file:

```text
settings.json
```

It controls:

- Default pets.
- Pet scale.
- Walking speed range.
- Bottom taskbar offset fallback.
- Speech bubbles on/off.
- Startup on/off.
- Gemini URL.
- Claude app path.
- Codex app path.

If `settings.json` is missing, AI PET creates it automatically with safe defaults.

#### 2. Better App Integration

Each pet can now save and test its launch target from the pet menu.

Right-click a pet and use:

- `Configure Claude launch...`
- `Configure Codex launch...`
- `Configure Gemini launch...`
- `Test app launch`

Claude and Codex save app paths:

```text
CLAUDE_APP_PATH
CODEX_APP_PATH
```

Gemini saves its URL:

```text
gemini_url
```

This means you no longer need to rely only on environment variables or built-in path guesses.

#### 3. Real Multi-Monitor Support

v1.1 improves monitor behavior using Windows APIs through `ctypes`.

Pets can now:

- Move to the monitor they are dragged to.
- Respect taskbars on different monitors.
- Stay inside the active monitor work area.
- Avoid disappearing on unusual display layouts.
- Keep speech bubbles inside the active monitor.

This was tested against a two-monitor layout where the second monitor had a different vertical offset.

#### 4. Optional Tray Icon

AI PET can now use a Windows system tray icon if optional dependencies are installed:

```powershell
python -m pip install pystray pillow
```

Tray menu actions:

- Show all pets.
- Hide all pets.
- Enable startup.
- Disable startup.
- Quit.

If `pystray` or Pillow is not installed, AI PET still works normally through the pet right-click menus.

#### 5. Pet Personalities

Each pet now feels more different.

Claude:

- Moves a bit slower.
- Pauses more often.
- Pauses for longer.
- Says more thoughtful phrases.
- Uses a warmer bubble color.

Codex:

- Moves faster.
- Pauses for shorter moments.
- Uses terminal-like phrases.
- Uses a dark terminal-style bubble.

Gemini:

- Drifts more gently.
- Uses comparison-style phrases.
- Sparkles more often.
- Uses a light blue/purple bubble style.

#### 6. Better Sprite And Animation System

The pets now animate more richly while staying memory-light.

New animation behavior:

- Multiple walking frames per pet.
- Direction-aware sprites that face the direction they walk.
- Dedicated sleeping frames.
- Dedicated happy frames that are not reused from surprised frames.
- Gemini sparkle particles.
- Codex cursor blink.
- Claude tiny hop.

The canvas now sizes itself using the largest sprite frame for each pet, so wider animation frames do not get clipped.

#### 7. Cleanup And Release Mode

v1.1 adds a clearer split between development and release usage.

Development mode:

```powershell
python .\little_ai_desktop.py --dev
```

`--dev` enables:

- Debug logs.
- Small debug bubbles.
- More useful local troubleshooting.

Release mode:

- Normal app launch stays quiet.
- The packaged `.exe` uses PyInstaller `--windowed`.
- The app opens without a console window.

#### 8. Updated Windows Executable

The `.exe` was rebuilt after the v1.1 changes:

```text
dist\AI PET.exe
```

The v1.1 build includes the latest source changes:

- Settings.
- Better launch configuration.
- Multi-monitor support.
- Optional tray support.
- Pet personalities.
- Sprite animation improvements.
- Release workflow cleanup.

---

## Developer Part

This section explains the implementation choices and coding thought process behind v1.1.

### Development Goal

v1.0 proved the idea worked:

- Tkinter could render tiny transparent desktop pets.
- Multiple pets could share one Tk event loop.
- Pets could move, react, and open AI apps.

v1.1 focused on making the app easier to configure, easier to release, and less fragile across real desktop setups.

The guiding principle was:

> Keep the app lightweight, but stop hard-coding things that users naturally need to change.

### Settings System

#### Problem

v1.0 stored many important values directly in code:

- Which pets open by default.
- Pet size.
- Walking speed.
- Taskbar offset.
- Whether bubbles should appear.
- Gemini URL.
- Claude and Codex app paths.

That made the app harder to customize without editing Python.

#### v1.1 Approach

v1.1 adds:

```python
DEFAULT_SETTINGS
SETTINGS_PATH
load_settings()
save_settings()
```

The app reads:

```text
settings.json
```

If the file does not exist, it writes a default one.

Helper functions keep the rest of the code simple:

```python
settings_bool()
settings_int()
settings_float_range()
settings_string()
settings_app_path()
update_setting()
update_app_path()
```

#### Why This Design

The settings system is intentionally plain JSON and standard-library only.

No database, no config framework, no new required dependency.

This keeps AI PET easy to inspect and easy to edit by hand.

### App Launch Configuration

#### Problem

v1.0 had launch candidates hard-coded into each `PetProfile`. It also supported environment variables like:

```text
CLAUDE_APP_PATH
CODEX_APP_PATH
```

But users still had to know where to set those values.

#### v1.1 Approach

v1.1 adds menu actions:

- Configure launch.
- Test app launch.

Claude and Codex use a file picker to save `.exe` paths.

Gemini uses a text dialog to save a URL.

Launch candidates are now resolved dynamically with:

```python
configured_launch_candidates()
```

That way, a newly saved launch path can work immediately without restarting the app.

### Multi-Monitor Support

#### Problem

v1.0 used Tk screen dimensions:

```python
winfo_screenwidth()
winfo_screenheight()
```

That worked for one monitor, but it broke down with real multi-monitor layouts.

For example:

- A second monitor can start at a negative Y coordinate.
- A side monitor can have a different height.
- Taskbars can exist on different monitors.
- The pet can get clamped to the primary display edge.

#### v1.1 Approach

v1.1 uses Windows monitor APIs through `ctypes`:

- `EnumDisplayMonitors`
- `GetMonitorInfoW`
- `MonitorFromPoint`
- `GetCursorPos`

The code introduces:

```python
WorkArea
DisplayMonitor
display_monitors()
monitor_work_area_for_point()
```

The pet tracks its current monitor work area:

```python
self.work_area
```

`screen_bounds()` now returns bounds for the active monitor work area instead of the primary screen.

#### Important Fix

During testing, dragging to the second monitor still got stuck at the primary monitor edge.

The cause was an unusual but common layout:

```text
Main monitor:   x=0..1920,    y=0..1080
Second monitor: x=1920..3456, y=-58..806
```

When dragging near the bottom edge, the cursor could enter the second monitor's X range but still be below its Y range.

So v1.1 added horizontal-range monitor selection:

```python
horizontal_matches
```

This lets the pet switch monitors once the cursor crosses into the other monitor's horizontal span.

### Optional Tray Icon

#### Problem

A tray icon is useful, but v1.0 was dependency-light.

Adding a required tray dependency would make the app heavier.

#### v1.1 Approach

v1.1 adds `TrayController`, but imports tray dependencies only inside the tray startup method:

```python
try:
    import pystray
    from PIL import Image, ImageDraw
except ImportError:
    return
```

So tray support is optional.

If dependencies are missing:

- No crash.
- No warning dialog.
- Pet menus still work.

#### Thread Safety

`pystray` callbacks can run outside Tk's main thread.

Tkinter should only be controlled from the Tk thread.

So `TrayController` uses:

```python
queue.SimpleQueue
root.after()
```

Tray callbacks enqueue commands, and Tk processes them safely later.

### Pet Personalities

#### Problem

In v1.0, pets looked different but shared too much behavior.

#### v1.1 Approach

`PetProfile` now contains behavior tuning fields:

```python
speed_multiplier
idle_countdown_range
idle_pause_frames
idle_phrase_chance
turn_chance
look_countdown_range
bubble_bg
bubble_fg
sparkle_chance
drift_factor
```

This lets each pet feel different without adding separate pet subclasses.

#### Why Profile Data Instead Of Subclasses

The pets still share the same runtime system.

Using data fields keeps behavior easy to compare and tune:

- Claude is slower and more thoughtful.
- Codex is faster and more terminal-like.
- Gemini is gentler and more sparkly.

This avoids duplicating movement and drawing code.

### Sprite And Animation System

#### Problem

v1.0 reused some sprites across multiple moods.

For example:

- Happy could reuse surprised.
- Sleeping could reuse idle.
- Walking had only one main pose.

#### v1.1 Approach

`PetProfile` now supports:

```python
walking_sprites
happy_sprites
sleeping_sprites
mirror_by_direction
tiny_hop
cursor_blink
sparkle_particles
```

`current_sprite()` chooses the right sprite for the current state.

`draw_sprite()` can mirror the sprite horizontally when the pet changes direction.

Additional draw-time effects are small canvas overlays:

```python
draw_sparkle_particles()
draw_cursor_blink()
```

#### Memory Choice

Sprites remain small tuples of pixel rows.

No sprite sheets, no image loading, no animation framework.

This keeps memory usage low and preserves the simple editability of v1.0.

### Release Workflow

#### Problem

Rebuilding the `.exe` manually is easy to forget.

Also, generated build files can clutter the repo.

#### v1.1 Approach

Added:

```text
make_release.ps1
```

It:

- Cleans old build artifacts.
- Runs `python -m py_compile`.
- Calls `scripts/build_exe.ps1`.
- Rebuilds `dist\AI PET.exe`.

`.gitignore` now treats `dist/` as generated output going forward.

#### Build Script Update

`scripts/build_exe.ps1` now checks whether optional tray dependencies are installed.

If they are available, the build includes tray support.

If they are not available, the build still works without tray support.

### Files Added Or Changed In v1.1

Added:

- `settings.json`
- `make_release.ps1`
- `PATCH_NOTES_AI_PET_v1.1.md`

Updated:

- `little_ai_desktop.py`
- `README.md`
- `.gitignore`
- `scripts/build_exe.ps1`
- `dist\AI PET.exe`

Preserved:

- `PATCH_NOTES_AI_PET_v1.0.md`

### Verification Performed

Checks used during v1.1 development:

```powershell
python -m py_compile little_ai_desktop.py
python .\little_ai_desktop.py --help
.\make_release.ps1
```

Additional manual checks:

- Dragging pets between two monitors.
- Rebuilding the `.exe`.
- Confirming tray dependencies were bundled in the release build when available.

---

## Known Limitations In v1.1

1. There is still no full in-app settings window.

   Settings are stored in `settings.json` and some launch settings can be edited through pet menus.

2. Tray support is optional.

   It requires `pystray` and Pillow. Without them, pet right-click menus remain the fallback.

3. Desktop startup is still command-file based.

   This keeps dependencies low, but a future installer could make this cleaner.

4. Pet collision behavior is still intentionally simple.

   It uses lightweight overlap checks, not a physics engine.

5. Pet positions are not persisted yet.

   Pets do not currently remember their last exact positions after closing.

---

## Ideas For The Next Patch

### Mini Installer

Possible goals:

- Build the `.exe`.
- Create or update Desktop shortcut.
- Optionally enable startup.
- Remove old app names and old artifacts.

### Hide / Sleep Mode

Useful menu actions:

- Hide this pet.
- Hide all pets.
- Sleep for 30 minutes.
- Wake all pets.
- Quiet mode with no bubbles.

### Save Pet Positions

Remember:

- Last pet positions.
- Follow mode state.
- Last selected pets.
- Whether pets were gathered or scattered.

This probably belongs with `settings.json`.

### In-App Settings Window

Possible settings UI:

- Default pets.
- Pet scale.
- Bubble on/off.
- Startup on/off.
- Gemini URL.
- Claude/Codex app paths.

---

## v1.1 Summary

AI PET v1.1 makes the app feel more complete.

It keeps the charm and simplicity of v1.0, but adds the things a real desktop app needs:

- Configurable settings.
- Better app launching.
- Real multi-monitor behavior.
- Optional tray control.
- More expressive pets.
- Cleaner builds.

This is still a lightweight Tkinter desktop pet, but v1.1 gives it a much stronger foundation for future patches.
