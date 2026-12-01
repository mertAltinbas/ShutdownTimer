# Shutdown Timer

A lightweight, cross-platform desktop utility built with Python and **PySide6** to schedule system power actions (`Shutdown`, `Restart`, `Sleep`, `Logout`, `Lock`) with a live countdown.

## Features

- **5 Power Actions:** Shutdown, Restart, Sleep, Logout, and Lock via native OS APIs and system commands.
- **Drift-Free Countdown:** Uses monotonic clock timing with a live progress bar, estimated execution time (ETA), and taskbar title updates.
- **Full Timer Controls:** Start, Pause, Resume, and Cancel at any time, with a confirmation prompt if you try to close the window while a timer is active.
- **Quick Presets:** Add `+5m`, `+15m`, `+30m`, `+1h`, or reset inputs with a single click.
- **Modern Dark UI:** High-DPI sharp rendering, custom numeric controls, Windows dark titlebar support, and a visual warning highlight during the final 10 seconds.

## Project Structure

```text
shutdown-timer/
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
│   └── main_window.py     # Main window layout and signal wiring
└── main.py                # Application entry point
```

## Run from Source

Requires **Python 3.10+**.

```bash
# Using pip
pip install PySide6
python main.py

# Using uv
uv sync
uv run python main.py
```

## Building a Standalone Executable

Use **PyInstaller** to package the application so it can be launched directly without Python or an IDE.

Install build dependencies:

```bash
pip install pyinstaller pillow
```

### Windows (`.exe`)

```bash
pyinstaller --noconfirm --onefile --windowed --name "ShutdownTimer" --icon "assets/timer.png" --add-data "assets/timer.png;assets" main.py
```

The standalone executable will be generated at `dist/ShutdownTimer.exe`.

### Linux / macOS

```bash
pyinstaller --noconfirm --onefile --windowed --name "ShutdownTimer" --icon "assets/timer.png" --add-data "assets/timer.png:assets" main.py
```

> **Tip:** Replace `--onefile` with `--onedir` for faster startup times at the cost of distributing a folder instead of a single binary.

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + Enter` | Start / Pause / Resume timer |
| `Esc` | Cancel active timer |

## Platform Notes

- **Windows:** Uses `shutdown.exe` for Shutdown/Restart/Logout and native Win32 API (`powrprof.dll` / `user32.dll` via `ctypes`) for Sleep and Lock.
- **Linux:** Uses `systemctl` and `loginctl` (with `xdg-screensaver` fallback for Lock).
- **macOS:** Uses `osascript` and `pmset`.