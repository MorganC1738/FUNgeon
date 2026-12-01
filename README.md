# FUNgeon

## Download and run

- Install **Python 3.10 or newer** and **PyCharm**.
- Download or clone the project:

  ```bash
  git clone https://github.com/MorganC1738/FUNgeon.git
  ```

  Or use **Code → Download ZIP** on GitHub and extract it.

- In PyCharm, choose **File → Open** and open the `FUNgeon` folder.
- Add a local virtual environment:
  - Open **Settings/Preferences → Project: FUNgeon → Python Interpreter**.
  - Choose **Add Interpreter → Add Local Interpreter**.
  - Select **Virtualenv Environment**, Python 3.10+, and `.venv`.
- Open the PyCharm terminal and install Arcade:

  ```bash
  python -m pip install "arcade>=3,<4"
  ```

- Open `fungeon_main.py`, right-click in the editor, and choose
  **Run 'fungeon_main'**.

You can also run the game from the project terminal with:

```bash
python fungeon_main.py
```

## Controls

Choose **HOW TO PLAY** on the main menu or press **H** for controls, inventory
instructions, abilities, enemies, loot, and consumables.

## Level files

- `fungeon_level.py` loads `levels/level1.txt` by default.
- Lines use one directive per line; blank lines and text after `#` are ignored.
- Supported directives:

  ```text
  size 800 600
  player 400 100
  chest 400 300
  enemy slime 250 450
  block 12 5
  ```

- `size` sets the room size in pixels.
- `player` adds exactly one spawn point.
- `chest` and `enemy` add a chest or enemy at pixel coordinates.
- Enemy names must match entries in `ENEMY_TYPES` in `fungeon_enemies.py`.
- `block` adds a 40-pixel stone tile using zero-based column and row values.
- Exit by changing `DEFAULT_LEVEL_PATH` in `fungeon_level.py` to another level
  file.

## Development notes

- Weapon definitions, drops, and consumables are in `fungeon_loot.py`.
- Enemy types and abilities are in `fungeon_enemies.py`.
- Press **P** during play to open the developer console.
