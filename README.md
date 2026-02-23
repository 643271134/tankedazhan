# Tank Battle Mini Game

A tiny top-down tank battle made with pygame.

## Setup

```powershell
# Use the Windows Python launcher to create and activate a virtual env
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```powershell
python main.py
```

## Controls

- Arrow keys: move / turn
- Space: shoot
- R: restart after game over
- Esc: quit
- Continue button: when you die a "Continue" button appears — click it with the mouse to restart immediately

## Notes & Troubleshooting

- If PowerShell says `python` or `python3` is not recognized, use the `py` launcher shown above or add Python to your PATH when installing Python.
- On some Windows setups pygame's font enumeration may crash; the game falls back to the default pygame font automatically. If you want a specific font (e.g. Consolas), place a `consolas.ttf` file in a `fonts/` folder next to `main.py`.

Enjoy! Feel free to ask for features (sound, enemies with health, levels, etc.).
