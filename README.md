# Shutdown Timer

A lightweight, cross-platform desktop utility built with Python and **PySide6** to schedule system power actions (`Shutdown`, `Restart`, `Sleep`, `Logout`, `Lock`) with a live countdown and system tray support.

## Download

Prebuilt standalone executables are automatically built and published on the [Releases](https://github.com/mertAltinbas/ShutdownTimer/releases/latest) page—no Python installation or terminal commands required.

- **Windows:** [Download ShutdownTimer-windows-x64.exe](https://github.com/mertAltinbas/ShutdownTimer/releases/latest/download/ShutdownTimer-windows-x64.exe)
- **Linux:** [Download ShutdownTimer-linux-x64](https://github.com/mertAltinbas/ShutdownTimer/releases/latest/download/ShutdownTimer-linux-x64)

Run the executable directly (on Linux, grant execute permission first with `chmod +x ShutdownTimer-linux-x64`).

> **Windows SmartScreen Note:** Because the binary is not signed with a paid code-signing certificate, Windows may show a *"Windows protected your PC"* prompt on first launch. Click **More info** → **Run anyway**.

## Features

- **5 Power Actions:** Shutdown, Restart, Sleep, Logout, and Lock via native OS APIs and system commands.
- **Drift-Free Countdown:** Uses monotonic clock timing with a live progress bar, estimated execution time (ETA), and taskbar title updates.
- **System Tray Integration:** Closing the window minimizes the app to the system tray while keeping active timers running. Left-click the tray icon to restore the window, or right-click to **Show/Hide**, **Cancel Timer**, or **Quit** completely.
- **Full Timer Controls:** Start, Pause, Resume, and Cancel at any time, with an exit confirmation prompt when quitting during an active countdown.
- **Quick Presets:** Add `+5m`, `+15m`, `+30m`, `+1h`, or reset inputs with a single click.
- **Modern Dark UI:** High-DPI sharp rendering, custom numeric controls, Windows dark titlebar support, and a visual warning highlight during the final 10 seconds.

## Project Structure

```text
shutdown-timer/
├── .github/
│   └── workflows/
│       ├── ci.yml         # Lint (Ruff) and syntax checks on push/PR
│       └── release.yml    # Automated Windows & Linux builds on version tags
├── assets/
│   └── timer.png          # Application icon
├── core/
│   ├── __init__.py
│   ├── power.py           # OS-specific power commands (Windows, Linux, macOS)
│   └── timer.py           # UI-independent countdown state machine
├── ui/
│   ├── __init__.py
│   ├── theme.py           # Stylesheet and Windows dark titlebar helper
│   ├── widgets.py         # Custom TimeUnitCard and spinbox widgets
│   └── main_window.py     # Main window layout, system tray, and signal wiring
├── main.py                # Application entry point
└── requirements.txt       # Runtime dependencies
```

## Run from Source

Requires **Python 3.10+**.

```bash
# Using pip
pip install -r requirements.txt
python main.py

# Using uv
uv sync
uv run python main.py
```

## Building Manually

Install build dependencies:

```bash
pip install -r requirements.txt pyinstaller pillow
```

### Windows (`.exe`)

```bash
pyinstaller --noconfirm --onefile --windowed --name "ShutdownTimer" --icon "assets/timer.png" --add-data "assets/timer.png;assets" main.py
```

### Linux / macOS

```bash
pyinstaller --noconfirm --onefile --windowed --name "ShutdownTimer" --icon "assets/timer.png" --add-data "assets/timer.png:assets" main.py
```

The generated executable will be placed in the `dist/` directory.

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + Enter` | Start / Pause / Resume timer |
| `Esc` | Cancel active timer |

## Platform Notes

- **Windows:** Uses `shutdown.exe` for Shutdown/Restart/Logout and native Win32 API (`powrprof.dll` / `user32.dll` via `ctypes`) for Sleep and Lock.
- **Linux:** Uses `systemctl` and `loginctl` (with `xdg-screensaver` fallback for Lock).
- **macOS:** Uses `osascript` and `pmset`.