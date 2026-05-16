"""
Управление процессом zapret (winws.exe) и .bat-стратегиями
из репозитория Flowseal/zapret-discord-youtube.
"""

from __future__ import annotations

import ctypes
import os
import subprocess
import sys
from pathlib import Path
from typing import Iterable


WINWS_EXE = "winws.exe"


def app_base_dir() -> Path:
    """Папка рядом с .exe (для PyInstaller) или с .py (в dev-режиме)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def is_admin() -> bool:
    """Проверяет, запущен ли процесс с правами администратора."""
    if os.name != "nt":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin() -> None:
    """Перезапускает текущий скрипт с UAC-запросом."""
    if os.name != "nt":
        return
    params = " ".join(f'"{a}"' for a in sys.argv)
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, params, None, 1
    )


def find_strategies(zapret_dir: Path) -> list[Path]:
    """Возвращает список .bat-стратегий (general*.bat) из папки zapret."""
    if not zapret_dir.exists():
        return []
    bats = sorted(zapret_dir.glob("general*.bat"))
    return bats


def is_running() -> bool:
    """Проверяет, запущен ли winws.exe в системе."""
    if os.name != "nt":
        return False
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", f"IMAGENAME eq {WINWS_EXE}"],
            creationflags=subprocess.CREATE_NO_WINDOW,
            stderr=subprocess.DEVNULL,
            text=True,
            errors="ignore",
        )
        return WINWS_EXE.lower() in out.lower()
    except Exception:
        return False


def stop() -> tuple[bool, str]:
    """Останавливает процесс winws.exe."""
    if os.name != "nt":
        return False, "Только Windows"
    try:
        result = subprocess.run(
            ["taskkill", "/F", "/IM", WINWS_EXE, "/T"],
            creationflags=subprocess.CREATE_NO_WINDOW,
            capture_output=True,
            text=True,
        )
        ok = result.returncode == 0
        msg = (result.stdout or result.stderr or "").strip()
        return ok, msg or ("Остановлено" if ok else "Ошибка остановки")
    except Exception as e:
        return False, str(e)


def run_bat(bat_path: Path) -> tuple[bool, str]:
    """
    Запускает выбранный .bat-скрипт стратегии.
    .bat сам поднимет winws.exe в свернутом окне.
    """
    if not bat_path.exists():
        return False, f"Файл не найден: {bat_path}"
    try:
        # Запускаем .bat в его директории, чтобы относительные пути работали
        subprocess.Popen(
            ["cmd.exe", "/c", "start", "", "/MIN", str(bat_path)],
            cwd=str(bat_path.parent),
            shell=False,
        )
        return True, f"Запущено: {bat_path.name}"
    except Exception as e:
        return False, str(e)


def install_service(zapret_dir: Path, strategy_bat: Path) -> tuple[bool, str]:
    """
    Регистрирует zapret как службу Windows через service.bat install.
    Требует прав администратора.
    """
    service_bat = zapret_dir / "service.bat"
    if not service_bat.exists():
        return False, "service.bat не найден"
    if not is_admin():
        return False, "Нужны права администратора"
    try:
        # service.bat ожидает интерактивного выбора стратегии — передаём имя файла
        # как переменную окружения, чтобы скрипт мог его подхватить.
        env = os.environ.copy()
        env["BAT_FILE"] = strategy_bat.name
        result = subprocess.run(
            ["cmd.exe", "/c", str(service_bat), "install"],
            cwd=str(zapret_dir),
            env=env,
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return result.returncode == 0, (result.stdout + result.stderr).strip()
    except Exception as e:
        return False, str(e)


def uninstall_service(zapret_dir: Path) -> tuple[bool, str]:
    """Удаляет службу zapret через service.bat uninstall."""
    service_bat = zapret_dir / "service.bat"
    if not service_bat.exists():
        return False, "service.bat не найден"
    if not is_admin():
        return False, "Нужны права администратора"
    try:
        result = subprocess.run(
            ["cmd.exe", "/c", str(service_bat), "uninstall"],
            cwd=str(zapret_dir),
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return result.returncode == 0, (result.stdout + result.stderr).strip()
    except Exception as e:
        return False, str(e)


def detect_zapret_dir(start: Path) -> Path | None:
    """
    Пытается найти распакованный zapret-discord-youtube рядом со скриптом
    или в стандартных местах.
    """
    candidates: Iterable[Path] = (
        start / "zapret",
        start,
        start / "zapret-discord-youtube",
        start.parent / "zapret",
        start.parent / "zapret-discord-youtube",
        Path.home() / "Downloads" / "zapret-discord-youtube",
    )
    for c in candidates:
        if (c / "general.bat").exists() and (c / "service.bat").exists():
            return c
    return None
