# AI PET

A tiny, low-RAM desktop pet experiment. Claude, Codex, and Gemini can walk along the bottom of the screen.

## Run

Use Python 3.10+ on Windows:

```powershell
python .\little_ai_desktop.py
```

By default, this opens every pet.

Start with Codex instead:

```powershell
python .\little_ai_desktop.py --pet codex
```

Start with Gemini instead:

```powershell
python .\little_ai_desktop.py --pet gemini
```

Run every pet at the same time:

```powershell
python .\little_ai_desktop.py --all
```

You can also list pets manually:

```powershell
python .\little_ai_desktop.py --pet claude,codex,gemini
```

## Controls

- Click the avatar to make it react and open or focus its app.
- Drag the avatar with the left mouse button. It changes expression while being dragged.
- Right-click an avatar for a small menu with app open, pet switching, gather/scatter, quit this pet, and quit all.
- Press `Esc` while the avatar is focused to quit.

## Animations

- Pets walk and bob gently.
- Pets occasionally pause for a short idle animation.
- Idle animations are lightweight sprite swaps: Claude blinks, Codex idles with its prompt face, and Gemini shifts into a calmer sparkle frame.

## Movement

- Pets walk at slightly random speeds.
- Pets sometimes pause and look around.
- Pets bounce softly when they reach a screen edge.
- Use the right-click menu to toggle `Follow cursor`.
- Pets stay above the taskbar on the primary display. Multi-monitor work-area support is planned around the `screen_bounds` helper.

## Moods

- Pets start in a normal mood.
- Clicking a pet makes it happy after the surprised frame.
- Dragging a pet makes it excited for a short time after release.
- Pets become sleepy if they go through several idle pauses without interaction.
- Right-click a pet to see its current mood at the top of the menu.

## Pet Interactions

- When multiple pets are running, they try to avoid overlapping.
- Pets sometimes walk toward another pet for a short time.
- When two pets meet, both pause and show a reaction frame.
- Right-click a pet and choose `Gather pets` or `Scatter pets` to arrange the group.

## Quick Actions

- `Ask <pet>` opens or focuses that pet's app/site.
- Claude can open or focus Claude.
- Codex can open or focus Codex, open this project folder, or open a terminal here.
- Gemini opens or focuses Gemini in Chrome at `https://gemini.google.com/app`.
- `Copy quick prompt` copies a small starter prompt to your clipboard.

## Startup

- On Windows, right-click a pet and choose `Enable startup` to run AI PET when you sign in.
- The startup option creates `AI PET.cmd` in your Windows Startup folder.
- `Disable startup` removes that file.
- The startup entry preserves the current pet selection, including `all`.
- A tray icon may be added later, but it would likely require a small dependency such as `pystray`.

## Packaging

The source app stays pure Python and standard-library only. Packaging uses PyInstaller as a build tool.

Generate the app icon:

```powershell
python .\scripts\create_icon.py
```

Build the Windows `.exe`:

```powershell
.\scripts\build_exe.ps1
```

The packaged app is written to:

```powershell
.\dist\AI PET.exe
```

## Speech Bubbles

- Clicking a pet shows an `opening ...` bubble.
- Dragging a pet shows a quick `woah!` bubble.
- Failed desktop app launch shows a `set APP_PATH?` bubble.
- Idle pets occasionally say short pet-specific phrases.
- Bubbles are tiny Tkinter windows and auto-hide after a moment.

## App Paths

The pet first tries to focus an open app window. If the app is not open, it tries common Windows install paths.

Gemini opens `https://gemini.google.com/app` in Chrome because it does not have a desktop app.

If your install lives somewhere else, set the matching app path before running:

```powershell
$env:CLAUDE_APP_PATH = "C:\Path\To\Claude.exe"
python .\little_ai_desktop.py
```

```powershell
$env:CODEX_APP_PATH = "C:\Path\To\Codex.exe"
python .\little_ai_desktop.py --pet codex
```

## Why This Is Lightweight

- Uses Python's built-in `tkinter`; no Electron or browser runtime.
- Draws the avatar directly on a canvas instead of loading sprite sheets.
- Uses a simple timer loop at modest frame timing.
- No background network calls, no model runtime, and no image libraries.

## Next Ideas

- Add Codex and Gemini avatars.
- Add simple idle animations.
- Add a tiny settings file for speed, size, and chosen character.
- Add optional startup behavior for Windows.
