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
instructions, abilities, enemies, loot, and consumables. Press **Esc** on the
main menu to quit.

Press **I** on the main menu to open the Item Index. Browse with **Up/Down**
or the mouse wheel, use **1–4** to filter by category, and press **Esc** to
return. Acquired items are saved to `~/.fungeon/discovered_items.json`;
undiscovered entries stay greyed out and marked **LOCKED**.

## Progression

- The first room starts with fewer, weaker enemies.
- Enemies gain health and damage as active play time increases.
- Chest rarity improves as rooms are cleared.
- A boss arena appears after every five normal rooms; defeating the boss
  advances the floor.
- New enemy encounters unlock from floor two onward, with later enemy groups
  and the Cinder Queen reserved for deeper floors.
- Sand Divers burrow toward the player before erupting, Spore Bombers fire
  radial volleys, and the Volt Monk combines close-range feints with shots.
- The Clockwork Leviathan fires curving spiral volleys; the Thorn Matriarch
  lays out rotating, crossing projectile lanes in its boss arena.
- New weapons, armor abilities, and consumables expand the loot choices;
  passive armor regeneration is limited to legendary and mythic tiers.

## Level files

- `fungeon_level.py` loads `levels/level1.txt` by default.
- Lines use one directive per line; blank lines and text after `#` are ignored.
- Supported directives:

  ```text
  size 800 600
  min_floor 2
  player 400 100
  chest 400 300
  enemy slime 250 450
  block 12 5
  ```

- `size` sets the room size in pixels.
- `min_floor` sets the first floor where a room can be selected; it defaults to 1.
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
