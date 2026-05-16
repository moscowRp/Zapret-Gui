"""
GUI-обёртка над zapret-discord-youtube (Flowseal).
Позволяет выбрать папку с распакованным проектом, выбрать стратегию (.bat)
и запускать/останавливать winws.exe одной кнопкой.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

import zapret_runner as zr


APP_TITLE = "Zapret GUI — Discord / YouTube"
CONFIG_FILE = zr.app_base_dir() / "zapret_gui_config.json"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ZapretApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title(APP_TITLE)
        self.geometry("780x560")
        self.minsize(720, 520)

        self.zapret_dir: Path | None = None
        self.strategies: list[Path] = []
        self.poll_job: str | None = None

        self._build_ui()
        self._load_config()
        self._refresh_status()
        self._start_status_polling()

    # ---------- UI ----------
    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Шапка ---
        header = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Zapret",
            font=ctk.CTkFont(size=28, weight="bold"),
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            text="Обход блокировок Discord и YouTube",
            font=ctk.CTkFont(size=13),
            text_color=("gray40", "gray70"),
        ).grid(row=1, column=0, sticky="w")

        self.admin_label = ctk.CTkLabel(
            header,
            text=self._admin_text(),
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("#1f7a1f", "#5fd35f") if zr.is_admin() else ("#a83232", "#ff6b6b"),
        )
        self.admin_label.grid(row=0, column=1, rowspan=2, sticky="e")

        # --- Папка проекта ---
        path_frame = ctk.CTkFrame(self)
        path_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        path_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(path_frame, text="Папка zapret:").grid(
            row=0, column=0, padx=(15, 10), pady=15, sticky="w"
        )
        self.path_entry = ctk.CTkEntry(path_frame, placeholder_text="Выберите папку с general.bat")
        self.path_entry.grid(row=0, column=1, sticky="ew", pady=15)
        ctk.CTkButton(
            path_frame, text="Обзор", width=90, command=self._choose_dir
        ).grid(row=0, column=2, padx=10, pady=15)
        ctk.CTkButton(
            path_frame, text="Авто", width=70, command=self._auto_detect
        ).grid(row=0, column=3, padx=(0, 15), pady=15)

        # --- Основная панель ---
        main = ctk.CTkFrame(self)
        main.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            main,
            text="Стратегия обхода (.bat)",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self.strategy_var = ctk.StringVar(value="")
        self.strategy_menu = ctk.CTkOptionMenu(
            main,
            variable=self.strategy_var,
            values=["—"],
            width=400,
            dynamic_resizing=False,
            command=lambda _=None: self._save_config(),
        )
        self.strategy_menu.grid(row=1, column=0, padx=15, pady=5, sticky="new")

        # Кнопки управления
        btns = ctk.CTkFrame(main, fg_color="transparent")
        btns.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        btns.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.start_btn = ctk.CTkButton(
            btns, text="▶  Запустить", height=44,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2e7d32", hover_color="#1b5e20",
            command=self._on_start,
        )
        self.start_btn.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.stop_btn = ctk.CTkButton(
            btns, text="■  Остановить", height=44,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#c62828", hover_color="#8e1c1c",
            command=self._on_stop,
        )
        self.stop_btn.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.install_btn = ctk.CTkButton(
            btns, text="⚙  Установить как службу", height=44,
            command=self._on_install_service,
        )
        self.install_btn.grid(row=0, column=2, padx=5, pady=5, sticky="ew")

        self.uninstall_btn = ctk.CTkButton(
            btns, text="✖  Удалить службу", height=44,
            fg_color=("#666", "#444"),
            command=self._on_uninstall_service,
        )
        self.uninstall_btn.grid(row=0, column=3, padx=5, pady=5, sticky="ew")

        # Статус и лог
        status_row = ctk.CTkFrame(main, fg_color="transparent")
        status_row.grid(row=3, column=0, sticky="ew", padx=15, pady=(10, 0))
        status_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(status_row, text="Статус:").grid(row=0, column=0, sticky="w")
        self.status_dot = ctk.CTkLabel(status_row, text="●", text_color="#888",
                                       font=ctk.CTkFont(size=18))
        self.status_dot.grid(row=0, column=1, sticky="w", padx=(8, 4))
        self.status_label = ctk.CTkLabel(status_row, text="не запущен")
        self.status_label.grid(row=0, column=2, sticky="w")

        self.log = ctk.CTkTextbox(main, height=140, font=ctk.CTkFont(family="Consolas", size=12))
        self.log.grid(row=4, column=0, sticky="nsew", padx=15, pady=15)
        self.log.configure(state="disabled")

        # --- Подвал ---
        footer = ctk.CTkLabel(
            self,
            text="Источник: github.com/Flowseal/zapret-discord-youtube",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray60"),
        )
        footer.grid(row=3, column=0, pady=(0, 10))

    # ---------- Действия ----------
    def _admin_text(self) -> str:
        return "● АДМИНИСТРАТОР" if zr.is_admin() else "● БЕЗ ПРАВ АДМИНА"

    def _choose_dir(self) -> None:
        d = filedialog.askdirectory(title="Папка zapret-discord-youtube")
        if d:
            self._set_dir(Path(d))

    def _auto_detect(self) -> None:
        here = zr.app_base_dir()
        found = zr.detect_zapret_dir(here)
        if found:
            self._set_dir(found)
            self._log(f"Найдено: {found}")
        else:
            messagebox.showwarning(
                "Не найдено",
                "Не удалось найти папку с general.bat и service.bat.\n"
                "Скачайте проект с github.com/Flowseal/zapret-discord-youtube "
                "и укажите путь вручную.",
            )

    def _set_dir(self, path: Path) -> None:
        self.zapret_dir = path
        self.path_entry.delete(0, "end")
        self.path_entry.insert(0, str(path))
        self._reload_strategies()
        self._save_config()

    def _reload_strategies(self) -> None:
        if not self.zapret_dir:
            self.strategies = []
            self.strategy_menu.configure(values=["—"])
            self.strategy_var.set("—")
            return
        self.strategies = zr.find_strategies(self.zapret_dir)
        names = [p.name for p in self.strategies] or ["—"]
        self.strategy_menu.configure(values=names)
        if self.strategies:
            current = self.strategy_var.get()
            if current not in names:
                self.strategy_var.set(names[0])
        else:
            self.strategy_var.set("—")

    def _selected_bat(self) -> Path | None:
        if not self.zapret_dir or not self.strategies:
            return None
        name = self.strategy_var.get()
        for p in self.strategies:
            if p.name == name:
                return p
        return None

    def _on_start(self) -> None:
        bat = self._selected_bat()
        if not bat:
            messagebox.showerror("Ошибка", "Сначала выберите папку и стратегию.")
            return
        if zr.is_running():
            if not messagebox.askyesno(
                "Уже запущено",
                "winws.exe уже работает. Перезапустить с новой стратегией?",
            ):
                return
            zr.stop()

        ok, msg = zr.run_bat(bat)
        self._log(msg)
        if not ok:
            messagebox.showerror("Не удалось запустить", msg)
        self.after(800, self._refresh_status)

    def _on_stop(self) -> None:
        ok, msg = zr.stop()
        self._log(msg)
        self.after(500, self._refresh_status)

    def _on_install_service(self) -> None:
        if not zr.is_admin():
            if messagebox.askyesno(
                "Нужны права администратора",
                "Установка службы требует прав администратора.\n"
                "Перезапустить программу с повышением прав?",
            ):
                zr.relaunch_as_admin()
                self.destroy()
            return
        bat = self._selected_bat()
        if not bat or not self.zapret_dir:
            messagebox.showerror("Ошибка", "Сначала выберите папку и стратегию.")
            return

        def _worker() -> None:
            ok, msg = zr.install_service(self.zapret_dir, bat)  # type: ignore[arg-type]
            self.after(0, lambda: self._log(msg))
            self.after(0, lambda: messagebox.showinfo(
                "Готово" if ok else "Ошибка", msg or "—"
            ))

        self._log("Установка службы…")
        threading.Thread(target=_worker, daemon=True).start()

    def _on_uninstall_service(self) -> None:
        if not zr.is_admin():
            messagebox.showwarning("Нужны права", "Запустите программу от администратора.")
            return
        if not self.zapret_dir:
            messagebox.showerror("Ошибка", "Сначала выберите папку.")
            return

        def _worker() -> None:
            ok, msg = zr.uninstall_service(self.zapret_dir)  # type: ignore[arg-type]
            self.after(0, lambda: self._log(msg))
            self.after(0, lambda: messagebox.showinfo(
                "Готово" if ok else "Ошибка", msg or "—"
            ))

        self._log("Удаление службы…")
        threading.Thread(target=_worker, daemon=True).start()

    # ---------- Статус ----------
    def _refresh_status(self) -> None:
        running = zr.is_running()
        if running:
            self.status_dot.configure(text_color="#43a047")
            self.status_label.configure(text="запущен (winws.exe активен)")
        else:
            self.status_dot.configure(text_color="#888")
            self.status_label.configure(text="не запущен")

    def _start_status_polling(self) -> None:
        self._refresh_status()
        self.poll_job = self.after(2000, self._start_status_polling)

    # ---------- Лог ----------
    def _log(self, text: str) -> None:
        if not text:
            return
        self.log.configure(state="normal")
        self.log.insert("end", text.rstrip() + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    # ---------- Конфиг ----------
    def _load_config(self) -> None:
        try:
            if CONFIG_FILE.exists():
                data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
                d = data.get("zapret_dir")
                s = data.get("strategy")
                if d and Path(d).exists():
                    self._set_dir(Path(d))
                if s:
                    self.strategy_var.set(s)
                return
        except Exception:
            pass
        # Авто-детект при первом запуске
        here = zr.app_base_dir()
        found = zr.detect_zapret_dir(here)
        if found:
            self._set_dir(found)

    def _save_config(self) -> None:
        try:
            CONFIG_FILE.write_text(
                json.dumps(
                    {
                        "zapret_dir": str(self.zapret_dir) if self.zapret_dir else "",
                        "strategy": self.strategy_var.get(),
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        except Exception:
            pass


def run() -> None:
    app = ZapretApp()
    app.mainloop()
