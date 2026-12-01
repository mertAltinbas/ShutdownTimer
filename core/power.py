from __future__ import annotations

import ctypes
import os
import platform
import shutil
import subprocess

ACTIONS = ("Shutdown", "Restart", "Sleep", "Logout", "Lock")


def _run_cmd(cmd: list[str]) -> tuple[bool, str]:
    kwargs = {}
    if platform.system() == "Windows":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False,
            **kwargs,
        )
        if result.returncode != 0:
            err = (result.stderr or result.stdout).strip()
            return False, err or f"Command exited with code {result.returncode}."
        return True, ""
    except FileNotFoundError:
        return False, f"Command not found: {cmd[0]}"
    except OSError as exc:
        return False, str(exc)


def execute_action(action: str) -> tuple[bool, str]:
    system = platform.system()
    if system == "Windows":
        return _execute_windows(action)
    if system == "Linux":
        return _execute_linux(action)
    if system == "Darwin":
        return _execute_macos(action)
    return False, f"Unsupported operating system: {system}"


def _execute_windows(action: str) -> tuple[bool, str]:
    if action == "Shutdown":
        return _run_cmd(["shutdown", "/s", "/f", "/t", "0"])
    if action == "Restart":
        return _run_cmd(["shutdown", "/r", "/f", "/t", "0"])
    if action == "Logout":
        return _run_cmd(["shutdown", "/l"])
    if action == "Sleep":
        ok = bool(ctypes.windll.powrprof.SetSuspendState(False, False, False))
        return (True, "") if ok else (False, "SetSuspendState failed.")
    if action == "Lock":
        ok = bool(ctypes.windll.user32.LockWorkStation())
        return (True, "") if ok else (False, "LockWorkStation failed.")
    return False, f"Unknown action: {action}"


def _execute_linux(action: str) -> tuple[bool, str]:
    if action == "Shutdown":
        return _run_cmd(["systemctl", "poweroff"])
    if action == "Restart":
        return _run_cmd(["systemctl", "reboot"])
    if action == "Sleep":
        return _run_cmd(["systemctl", "suspend"])
    if action == "Logout":
        session_id = os.environ.get("XDG_SESSION_ID")
        if session_id:
            return _run_cmd(["loginctl", "terminate-session", session_id])
        user = os.environ.get("USER", "")
        if user:
            return _run_cmd(["loginctl", "terminate-user", user])
        return False, "Could not determine active user session to log out."
    if action == "Lock":
        if shutil.which("loginctl"):
            return _run_cmd(["loginctl", "lock-session"])
        if shutil.which("xdg-screensaver"):
            return _run_cmd(["xdg-screensaver", "lock"])
        return False, "Neither loginctl nor xdg-screensaver is available."
    return False, f"Unknown action: {action}"


def _execute_macos(action: str) -> tuple[bool, str]:
    if action == "Shutdown":
        return _run_cmd(["osascript", "-e", 'tell app "System Events" to shut down'])
    if action == "Restart":
        return _run_cmd(["osascript", "-e", 'tell app "System Events" to restart'])
    if action == "Sleep":
        return _run_cmd(["pmset", "sleepnow"])
    if action == "Logout":
        return _run_cmd(["osascript", "-e", 'tell app "System Events" to log out'])
    if action == "Lock":
        return _run_cmd(["pmset", "displaysleepnow"])
    return False, f"Unknown action: {action}"