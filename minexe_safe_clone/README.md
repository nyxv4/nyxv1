# MINEXE Safe Clone (UI demo only)

A clean, local Python re-creation of the **look** of the MINEXE menu.
The original file in Downloads was **not modified, executed, or copied**.

## Run it

Double-click `run.bat`, or:

```
python minexe_safe_clone.py
```

Requires only Python 3 and Tkinter (built into standard Windows Python). No installs, no admin.

## What this version does NOT do (the "issues" removed)

| Original problem | Safe clone |
|---|---|
| Login / license server (`api.minexe.win`) that can lock you out when outdated | No account, no network, no login at all |
| Needs administrator rights; antivirus blocks it | Runs as a normal user, nothing to block |
| Attaches to `RobloxPlayerBeta.exe`, reads/writes process memory, breaks on every Roblox update ("offsets") | Never touches any game/process; preview uses fake moving dummies |
| Unsigned, packed/protected EXE (random section names, fake 2031 timestamp) | Plain readable Python source — audit every line |
| Auto-updater + telemetry | None |
| Crashes tied to game builds | Can't crash from game updates; there is no game |

## What it does

- Dark cheat-menu style window: sidebar tabs (**Combat, Player ESP, World ESP, MM2, Misc, Config**)
- The same settings names found in the original's strings (Aim Assist, Silent Aim, Projectile Aim, Triggerbot, Name/Distance ESP, skip teammates, chest/bed/gen/ore ESP, MM2 role ESP, snaplines, FOV…)
- A **live fake preview**: moving dummy players with ESP boxes/names/distances/health bars, world-item markers, aim-FOV circle, snaplines, watermark, session timer/FPS
- Toggles and sliders actually change the preview (e.g. "Don't draw ESP on teammates", box style Full/Corner, FOV radius)
- **Config tab**: Save / Load / Reset — settings persist to `config.json` next to the script

All combat/ESP toggles are **cosmetic labels in this demo** — they draw the preview and nothing else. It does not aim, inject, hook, or modify any game, and is not affiliated with MINEXE or Roblox.

## Files

- `minexe_safe_clone.py` — the whole app (stdlib only)
- `run.bat` — double-click launcher
- `config.json` — created when you press "Save config"
