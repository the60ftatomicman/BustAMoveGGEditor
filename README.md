Bust-A-Move GG Editor
This tool will let you "paint" levels for Bust-A-Move GG as well as select which background you wish to use.<br>
It will generate an IPS file for this ROM.

All the features below work, and a patched ROM has been tested in an emulator. See [docs/TODO.md](docs/TODO.md) for
open questions and cleanup.

## Abilities ##
- Modify the bubble layouts for each level
- Modify the bubble colors themselves
- Modify which background is associated with which level

## Constraints ##
- You cannot edit the boss level (level 100)
- You cannot edit Backgrounds, but rather select from the ones available already to assign to levels
- You cannot modify the length of 100 levels.
- You cannot modify the bubble color PER level. It's only global
- You cannot define new bubble types.

## Instructions to Start ##
You need Windows, Python 3 (tested with 3.10) and your own copy of `Bust-A-Move (USA).gg`. The ROM is not included.

From the project folder:
1) Run `py -3 -m pip install -r requirements.txt`
2) Run `py -3 main.py`

Use `py -3` rather than `python`, since `python` can point at an older Python 2 install.
The `roms/` folder is ignored by git, so it is a safe place to keep your ROM.

## How to use the Editor ##
1) Click **Open a File** and pick your ROM. The levels, backgrounds and palette are read from it.
2) Pick a level from **Levels** (1 to 99). Its background and bubbles are shown.
3) Pick a different **Background** to change it for that level.
4) Click a palette color to select it, then click the square at the top to change it. The Game Gear has fewer colors
   than the picker, so you get the closest match at or below the one you picked.
5) Pick a bubble from the **Bubble** list, then click or drag on the grid to paint it. Right click or drag to erase.
   Special bubbles have a letter: F for fire, W for water, L for lightning. `?` is probably a random bubble.
6) **Grid size** changes how large the bubble grid is drawn.
7) Click **Save IPS Patch** to save your changes, then apply the patch to a copy of your ROM with any IPS patcher.

The editor never writes to your ROM. Good to know:
- Save before you close the editor or open another ROM. It doesn't warn you about unsaved changes.
- To carry on later, open your patched ROM. The next patch will only hold the changes made since then, so apply it
  to that patched ROM, not the original.

## More documentation ##
- [docs/architecture.md](docs/architecture.md) - how the code fits together
- [docs/bustamove_gg_RAMROM_notes.md](docs/bustamove_gg_RAMROM_notes.md) - where the data lives in the ROM
- [docs/TODO.md](docs/TODO.md) - what is left to finish
