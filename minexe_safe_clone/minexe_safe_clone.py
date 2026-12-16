"""
MINEXE Safe Clone - UI demo only.

This is a clean, local re-creation of the *look* of a cheat menu.
It does NOT:
  - attach to Roblox or any other process
  - read/write any process memory
  - use the network, login server, license check, or updater
  - require administrator rights
  - inject, hook, or modify any game

All toggles only affect the fake preview drawn on the canvas.
Original file is untouched.
"""

import json
import math
import os
import random
import time
import tkinter as tk
from tkinter import messagebox

APP_TITLE = "MINEXE Safe Clone"
VERSION = "1.0.0-safe"
CONFIG_NAME = "config.json"
HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, CONFIG_NAME)

# ---------------------------------------------------------------- theme
BG        = "#0d0f14"
PANEL     = "#151923"
PANEL2    = "#1b2030"
SIDEBAR   = "#11141d"
ACCENT    = "#8b5cf6"
ACCENT2   = "#22d3ee"
TEXT      = "#e8eaf2"
MUTED     = "#9aa3b8"
GREEN     = "#34d399"
RED       = "#f87171"
AMBER     = "#fbbf24"

# ---------------------------------------------------------------- settings
# (key, label, default, tab)
TOGGLES = [
    # Combat
    ("aim_assist",        "Aim Assist (demo)",                 False, "Combat"),
    ("silent_aim",        "Silent Aim (demo)",                 False, "Combat"),
    ("projectile_aim",    "Projectile Aim (demo)",             False, "Combat"),
    ("triggerbot",        "Triggerbot (demo)",                 False, "Combat"),
    ("killaura",          "KillAura (demo label only)",        False, "Combat"),
    ("aim_visible_only",  "Only aim at visible targets",       True,  "Combat"),
    ("aim_team_check",    "Never aim at your own team",        True,  "Combat"),
    ("aim_fov_circle",    "Draw aim FOV circle",               True,  "Combat"),
    ("snaplines",         "Snaplines to target",               False, "Combat"),
    # Player ESP
    ("player_esp",        "Player ESP",                        True,  "Player ESP"),
    ("name_esp",          "Name ESP",                          True,  "Player ESP"),
    ("distance_esp",      "Distance ESP",                      True,  "Player ESP"),
    ("health_bar",        "Health bar",                        True,  "Player ESP"),
    ("skip_teammates",    "Don't draw ESP on teammates",       False, "Player ESP"),
    # World ESP
    ("chest_esp",         "Chest ESP",                         False, "World ESP"),
    ("bed_esp",           "Bed ESP",                           False, "World ESP"),
    ("gen_esp",           "Generator ESP",                     False, "World ESP"),
    ("ore_esp",           "Ore ESP",                           False, "World ESP"),
    ("loot_esp",          "Dropped Loot ESP",                  False, "World ESP"),
    ("kit_esp",           "Kit ESP (master)",                  False, "World ESP"),
    # MM2
    ("mm2_role_esp",      "MM2 Role ESP",                      False, "MM2"),
    ("mm2_show_roles",    "Show murderer / sheriff names",     True,  "MM2"),
    # Misc
    ("watermark",         "Show watermark",                    True,  "Misc"),
    ("show_fps",          "Show FPS counter",                  True,  "Misc"),
    ("streamproof_label", "Streamproof overlay (label only)",  False, "Misc"),
]

SLIDERS = [
    # (key, label, default, min, max, tab)
    ("fov_radius",  "Aim FOV radius",        120, 30,  260, "Combat"),
    ("esp_size",    "ESP box scale",         100, 60,  160, "Player ESP"),
    ("text_size",   "ESP text size",         10,  8,   16,  "Player ESP"),
    ("fps_cap",     "FPS cap (display only)", 144, 30,  360, "Misc"),
]

TABS = ["Combat", "Player ESP", "World ESP", "MM2", "Misc", "Config"]


class SafeMinexeClone(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_TITLE} v{VERSION} — DEMO")
        self.geometry("1120x720")
        self.minsize(940, 600)
        self.configure(bg=BG)
        self.protocol("WM_DELETE_WINDOW", self.close_cleanly)

        self.start_time = time.time()
        self.fps_frames = 0
        self.fps_value = 0
        self.fps_last = time.time()

        # state
        self.vars_bool = {}
        self.vars_num = {}
        self.box_style = tk.StringVar(value="Full")
        for key, _label, default, _tab in TOGGLES:
            self.vars_bool[key] = tk.BooleanVar(value=default)
        for key, _label, default, _lo, _hi, _tab in SLIDERS:
            self.vars_num[key] = tk.IntVar(value=default)

        # fake preview entities (not a real game)
        random.seed(7)
        self.entities = [
            {"name": "Dummy_Enemy1",  "x": 300, "y": 150, "vx":  1.4, "vy":  0.6, "team": False, "role": None,       "hp": 82},
            {"name": "Dummy_Enemy2",  "x": 520, "y": 220, "vx": -1.1, "vy":  0.9, "team": False, "role": "Murderer", "hp": 64},
            {"name": "Dummy_Team",    "x": 210, "y": 260, "vx":  0.8, "vy": -0.5, "team": True,  "role": None,       "hp": 100},
            {"name": "Dummy_Sheriff", "x": 640, "y": 140, "vx": -0.7, "vy":  1.2, "team": False, "role": "Sheriff",  "hp": 91},
        ]
        self.world_items = [
            ("chest_esp", "CHEST",   120, 330, AMBER),
            ("bed_esp",   "BED",     700, 320, RED),
            ("gen_esp",   "GEN",     430, 340, GREEN),
            ("ore_esp",   "ORE",     580, 300, ACCENT2),
            ("loot_esp",  "LOOT",    250, 300, TEXT),
        ]

        self._build_ui()
        self._show_tab("Combat")
        self._update_loop()
        self._tick_clock()

    # ------------------------------------------------------------- UI
    def _build_ui(self):
        # top banner
        banner = tk.Frame(self, bg=PANEL2, height=54)
        banner.pack(fill="x")
        banner.pack_propagate(False)
        tk.Label(banner, text="◆  MINEXE", bg=PANEL2, fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=14, pady=10)
        tk.Label(banner, text="SAFE CLONE", bg=ACCENT, fg="white",
                 font=("Segoe UI", 9, "bold"), padx=8, pady=2).pack(side="left", padx=2)
        tk.Label(banner, text="● DEMO — not attached to any game  •  no memory access  •  no network  •  no login",
                 bg=PANEL2, fg=GREEN, font=("Segoe UI", 10)).pack(side="left", padx=12)
        tk.Label(banner, text=f"v{VERSION}", bg=PANEL2, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="right", padx=14)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)

        # sidebar
        side = tk.Frame(body, bg=SIDEBAR, width=170)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(side, text="MENU", bg=SIDEBAR, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=16, pady=(16, 8))
        self.tab_buttons = {}
        for tab in TABS:
            b = tk.Button(side, text=tab, anchor="w", relief="flat", bd=0,
                          bg=SIDEBAR, fg=TEXT, activebackground=PANEL2,
                          activeforeground=TEXT, font=("Segoe UI", 11),
                          padx=16, pady=9, cursor="hand2",
                          command=lambda t=tab: self._show_tab(t))
            b.pack(fill="x", padx=8, pady=1)
            self.tab_buttons[tab] = b

        tk.Label(side, text="Local user:\nGuest (demo)\nNo account needed",
                 bg=SIDEBAR, fg=MUTED, font=("Segoe UI", 9), justify="left").pack(
                     side="bottom", anchor="w", padx=16, pady=16)

        # settings column
        self.settings_host = tk.Frame(body, bg=PANEL, width=340)
        self.settings_host.pack(side="left", fill="y")
        self.settings_host.pack_propagate(False)
        self.tab_frames = {}
        for tab in TABS:
            f = tk.Frame(self.settings_host, bg=PANEL)
            self.tab_frames[tab] = f
            tk.Label(f, text=tab, bg=PANEL, fg=TEXT,
                     font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=18, pady=(16, 4))
            tk.Label(f, text="Demo only — changes affect the preview →",
                     bg=PANEL, fg=MUTED, font=("Segoe UI", 9, "italic")).pack(
                         anchor="w", padx=18, pady=(0, 10))

        # toggles
        for key, label, _default, tab in TOGGLES:
            frame = self.tab_frames[tab]
            cb = tk.Checkbutton(
                frame, text=label, variable=self.vars_bool[key],
                bg=PANEL, fg=TEXT, activebackground=PANEL, activeforeground=TEXT,
                selectcolor=PANEL2, font=("Segoe UI", 11), anchor="w",
                highlightthickness=0, bd=0, cursor="hand2",
            )
            cb.pack(fill="x", padx=18, pady=3)

        # box style (Player ESP tab)
        pf = self.tab_frames["Player ESP"]
        tk.Label(pf, text="Box style", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", padx=18, pady=(12, 2))
        style_menu = tk.OptionMenu(pf, self.box_style, "Full", "Corner",
                                   command=lambda _v: None)
        style_menu.configure(bg=PANEL2, fg=TEXT, relief="flat", font=("Segoe UI", 10))
        style_menu["menu"].configure(bg=PANEL2, fg=TEXT)
        style_menu.pack(fill="x", padx=18)

        # sliders
        for key, label, _d, lo, hi, tab in SLIDERS:
            frame = self.tab_frames[tab]
            tk.Label(frame, text=label, bg=PANEL, fg=TEXT,
                     font=("Segoe UI", 11)).pack(anchor="w", padx=18, pady=(12, 0))
            row = tk.Frame(frame, bg=PANEL)
            row.pack(fill="x", padx=14)
            sc = tk.Scale(row, from_=lo, to=hi, orient="horizontal",
                          variable=self.vars_num[key], bg=PANEL, fg=MUTED,
                          troughcolor=PANEL2, highlightthickness=0, bd=0,
                          activebackground=ACCENT, font=("Segoe UI", 8), showvalue=True)
            sc.pack(fill="x")
            # theme the trough roughly; tkinter scale styling is limited

        # Config tab buttons
        cf = self.tab_frames["Config"]
        for text, cmd in [
            ("Save config", self.save_config),
            ("Load config", self.load_config),
            ("Reset to defaults", self.reset_defaults),
        ]:
            tk.Button(cf, text=text, bg=ACCENT if text == "Save config" else PANEL2,
                      fg="white", activebackground=ACCENT2, activeforeground="white",
                      relief="flat", bd=0, font=("Segoe UI", 11, "bold"),
                      padx=12, pady=9, cursor="hand2", command=cmd).pack(
                          fill="x", padx=18, pady=5)
        self.config_status = tk.Label(cf, text="Config: not saved yet.\nSaved to config.json next to this script.",
                                      bg=PANEL, fg=MUTED, font=("Segoe UI", 9), justify="left")
        self.config_status.pack(anchor="w", padx=18, pady=10)
        tk.Label(cf, text="Issues removed vs original:\n• no login / license server\n• no admin rights\n• no outdated-build lockout\n• no game attach / offsets\n• no updater / telemetry\n• no network at all",
                 bg=PANEL, fg=GREEN, font=("Segoe UI", 10), justify="left").pack(
                     anchor="w", padx=18, pady=8)

        # preview column
        preview_host = tk.Frame(body, bg=BG)
        preview_host.pack(side="left", fill="both", expand=True)
        tk.Label(preview_host, text="Live preview (fake scene — toggles you play with over there appear here)",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10, "italic")).pack(anchor="w", padx=16, pady=(14, 6))
        self.canvas = tk.Canvas(preview_host, bg="#101522", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        self.canvas.bind("<Configure>", lambda _e: self._draw())

        self.status_label = tk.Label(preview_host, text="", bg=BG, fg=ACCENT2,
                                     font=("Segoe UI", 10), anchor="w")
        self.status_label.pack(fill="x", padx=16, pady=(0, 2))
        self.footer_label = tk.Label(
            preview_host,
            text="Fan-made UI demo for learning. Not affiliated with MINEXE or Roblox. "
                 "Does not interact with any game.",
            bg=BG, fg=MUTED, font=("Segoe UI", 8), anchor="w", justify="left")
        self.footer_label.pack(fill="x", padx=16, pady=(0, 10))

        # bottom bar
        bottom = tk.Frame(self, bg=PANEL2, height=40)
        bottom.pack(fill="x")
        bottom.pack_propagate(False)
        self.clock_label = tk.Label(bottom, text="", bg=PANEL2, fg=TEXT,
                                    font=("Segoe UI", 10))
        self.clock_label.pack(side="left", padx=14)
        tk.Button(bottom, text="Close demo", bg=RED, fg="white", relief="flat", bd=0,
                  font=("Segoe UI", 10, "bold"), padx=14, pady=5, cursor="hand2",
                  command=self.close_cleanly).pack(side="right", padx=12, pady=6)

    def _show_tab(self, tab):
        for name, frame in self.tab_frames.items():
            frame.pack_forget()
        self.tab_frames[tab].pack(fill="both", expand=True)
        for name, btn in self.tab_buttons.items():
            btn.configure(bg=ACCENT if name == tab else SIDEBAR)

    # ------------------------------------------------------------- preview
    def _update_loop(self):
        w = max(self.canvas.winfo_width(), 200)
        h = max(self.canvas.winfo_height(), 200)
        self.fps_frames += 1
        now = time.time()
        if now - self.fps_last >= 1.0:
            self.fps_value = self.fps_frames
            self.fps_frames = 0
            self.fps_last = now

        for e in self.entities:
            e["x"] += e["vx"]; e["y"] += e["vy"]
            if e["x"] < 50 or e["x"] > w - 50: e["vx"] *= -1
            if e["y"] < 70 or e["y"] > h - 90: e["vy"] *= -1
            e["x"] = max(30, min(w - 30, e["x"]))
            e["y"] = max(60, min(h - 60, e["y"]))

        self._draw()
        self.after(33, self._update_loop)  # ~30 fps preview

    def _tick_clock(self):
        elapsed = int(time.time() - self.start_time)
        mm, ss = divmod(elapsed, 60)
        fps_txt = f"FPS {self.fps_value}   " if self.vars_bool["show_fps"].get() else ""
        self.clock_label.configure(
            text=f"{fps_txt}Session {mm:02d}:{ss:02d}   •   User: Guest (local)   •   Status: SAFE DEMO"
        )
        self.after(500, self._tick_clock)

    def _draw(self):
        c = self.canvas
        if not c.winfo_exists():
            return
        c.delete("all")
        w = max(c.winfo_width(), 200)
        h = max(c.winfo_height(), 200)
        cx, cy = w // 2, h // 2

        # fake ground / sky
        c.create_rectangle(0, 0, w, h, fill="#101522", outline="")
        c.create_rectangle(0, int(h * 0.72), w, h, fill="#18251c", outline="")
        for gx in range(0, w, 64):
            c.create_line(gx, int(h * 0.72), gx, h, fill="#1f3326", width=1)

        scale = self.vars_num["esp_size"].get() / 100.0
        text_size = self.vars_num["text_size"].get()
        fov = self.vars_num["fov_radius"].get()
        show_aim = (self.vars_bool["aim_fov_circle"].get()
                    and (self.vars_bool["aim_assist"].get()
                         or self.vars_bool["silent_aim"].get()
                         or self.vars_bool["projectile_aim"].get()
                         or self.vars_bool["triggerbot"].get()))
        # fainter FOV hint even with no combat toggle on, so users see it
        if self.vars_bool["aim_fov_circle"].get() and not show_aim:
            c.create_oval(cx - fov, cy - fov, cx + fov, cy + fov,
                          outline="#3a4160", width=1, dash=(4, 4))
            show_aim = False

        nearest = None
        nearest_d = 10 ** 9

        # world items
        for key, label, ix, iy, col in self.world_items:
            if not self.vars_bool[key].get():
                continue
            x = min(ix, w - 60); y = min(iy, h - 40)
            c.create_rectangle(x - 14, y - 10, x + 14, y + 10, outline=col, width=2)
            c.create_text(x, y - 18, text=label, fill=col,
                          font=("Segoe UI", max(8, text_size - 2), "bold"))

        # players
        if self.vars_bool["player_esp"].get():
            for e in self.entities:
                if e["team"] and self.vars_bool["skip_teammates"].get():
                    continue
                # team check for aim: teammates excluded from 'target'
                x, y = e["x"], e["y"]
                bw, bh = 34 * scale, 62 * scale
                ts = e["team"]
                if self.vars_bool["mm2_role_esp"].get() and e.get("role") == "Murderer":
                    col = RED
                elif self.vars_bool["mm2_role_esp"].get() and e.get("role") == "Sheriff":
                    col = "#60a5fa"
                else:
                    col = GREEN if ts else RED

                # box: full or corner style
                if self.box_style.get() == "Corner":
                    L = 12 * scale
                    pts = [(x-bw/2, y-bh/2, x-bw/2+L, y-bh/2), (x-bw/2, y-bh/2, x-bw/2, y-bh/2+L),
                           (x+bw/2-L, y-bh/2, x+bw/2, y-bh/2), (x+bw/2, y-bh/2, x+bw/2, y-bh/2+L),
                           (x-bw/2, y+bh/2-L, x-bw/2, y+bh/2), (x-bw/2, y+bh/2, x-bw/2+L, y+bh/2),
                           (x+bw/2-L, y+bh/2, x+bw/2, y+bh/2), (x+bw/2, y+bh/2-L, x+bw/2, y+bh/2)]
                    for a, b, cc, d in pts:
                        c.create_line(a, b, cc, d, fill=col, width=2)
                else:
                    c.create_rectangle(x - bw/2, y - bh/2, x + bw/2, y + bh/2,
                                       outline=col, width=2)
                # head dot
                c.create_oval(x - 6*scale, y - bh/2 - 4, x + 6*scale, y - bh/2 + 8*scale,
                              outline=col, width=1)

                label_lines = []
                if self.vars_bool["name_esp"].get():
                    label_lines.append(e["name"])
                if (self.vars_bool["mm2_role_esp"].get()
                        and self.vars_bool["mm2_show_roles"].get() and e.get("role")):
                    label_lines.append(f"[{e['role']}]")
                if self.vars_bool["distance_esp"].get():
                    dist = int(math.hypot(x - cx, y - cy) / 3) + 12
                    label_lines.append(f"{dist}m")
                if label_lines:
                    c.create_text(x, y - bh/2 - 22 - (len(label_lines)-1)*7,
                                  text="\n".join(label_lines), fill=TEXT,
                                  font=("Segoe UI", text_size, "bold"), justify="center")
                if self.vars_bool["health_bar"].get():
                    hpw = bw
                    hx = x - hpw/2
                    c.create_rectangle(hx, y + bh/2 + 4, hx + hpw, y + bh/2 + 9,
                                       fill="#2a2f45", outline="")
                    c.create_rectangle(hx, y + bh/2 + 4, hx + hpw * e["hp"]/100.0,
                                       y + bh/2 + 9, fill=GREEN, outline="")

                if not (ts and self.vars_bool["aim_team_check"].get()):
                    d = math.hypot(x - cx, y - cy)
                    if d < nearest_d:
                        nearest_d, nearest = d, e

        # FOV circle on top when a combat demo feature is on
        if show_aim:
            c.create_oval(cx - fov, cy - fov, cx + fov, cy + fov,
                          outline=ACCENT2, width=2)
            c.create_text(cx, cy - fov - 12, text="AIM FOV (demo)", fill=ACCENT2,
                          font=("Segoe UI", 9, "bold"))
            if self.vars_bool["snaplines"].get() and nearest is not None:
                c.create_line(cx, cy, nearest["x"], nearest["y"], fill=AMBER, width=1)

        # crosshair
        c.create_line(cx - 10, cy, cx - 3, cy, fill=TEXT, width=1)
        c.create_line(cx + 3, cy, cx + 10, cy, fill=TEXT, width=1)
        c.create_line(cx, cy - 10, cx, cy - 3, fill=TEXT, width=1)
        c.create_line(cx, cy + 3, cx, cy + 10, fill=TEXT, width=1)

        if self.vars_bool["watermark"].get():
            c.create_text(10, 14, anchor="nw", text="MINEXE Safe Clone | DEMO",
                          fill=ACCENT2, font=("Segoe UI", 10, "bold"))
            if nearest is not None and show_aim and nearest_d <= fov:
                c.create_text(w - 10, 14, anchor="ne",
                              text="Target in FOV (demo only)",
                              fill=AMBER, font=("Segoe UI", 10, "bold"))

        # status line under canvas
        combat_on = [k for k in ("aim_assist", "silent_aim", "projectile_aim", "triggerbot", "killaura")
                     if self.vars_bool[k].get()]
        if combat_on:
            names = ", ".join(k.replace("_", " ").title() for k in combat_on)
            self.status_label.configure(
                text=f"Demo combat labels ON: {names} — these do nothing to any game; they only draw the preview above.")
        else:
            self.status_label.configure(
                text="No combat demo toggles on. Turn one on (left) to see the FOV / snapline preview.")

    # ------------------------------------------------------------- config
    def _collect(self):
        data = {k: bool(v.get()) for k, v in self.vars_bool.items()}
        data.update({k: int(v.get()) for k, v in self.vars_num.items()})
        data["box_style"] = self.box_style.get()
        return data

    def save_config(self):
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(self._collect(), f, indent=2)
            self.config_status.configure(text=f"Saved ✓\n{CONFIG_PATH}")
        except OSError as exc:
            messagebox.showerror(APP_TITLE, f"Could not save config:\n{exc}")

    def load_config(self):
        if not os.path.exists(CONFIG_PATH):
            messagebox.showinfo(APP_TITLE, "No config.json found yet. Save one first.")
            return
        try:
            with open(CONFIG_PATH, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as exc:
            messagebox.showerror(APP_TITLE, f"Could not load config:\n{exc}")
            return
        for k, v in self.vars_bool.items():
            if k in data: v.set(bool(data[k]))
        for k, v in self.vars_num.items():
            if k in data: v.set(int(data[k]))
        if "box_style" in data:
            self.box_style.set(str(data["box_style"]))
        self.config_status.configure(text=f"Loaded ✓\n{CONFIG_PATH}")

    def reset_defaults(self):
        for key, _l, default, _t in TOGGLES:
            self.vars_bool[key].set(default)
        for key, _l, default, _lo, _hi, _t in SLIDERS:
            self.vars_num[key].set(default)
        self.box_style.set("Full")
        self.config_status.configure(text="Reset to defaults (not saved).")

    def close_cleanly(self):
        self.destroy()


if __name__ == "__main__":
    app = SafeMinexeClone()
    app.mainloop()
