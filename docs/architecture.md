# Architecture

A Tkinter desktop app. `main.py` opens the window defined in `app/editor_app.py`.

## Data flow

```
ROM file -> parse_rom / LevelParse -> Struct_Game -> controls -> Struct_Game -> IPS patch
            (app/file_io)             (in memory)    (the UI)    (edits)        (ips.py)
```

`Struct_Game` is the single source of truth. Controls show what is in it, and every edit should go back into it.
The ROM file is only ever read.

## Where things are

| Path | What it does |
|---|---|
| `app/editor_app.py` | Builds the window and connects control events to `Struct_Game` |
| `app/data_structures/game_structures.py` | `Struct_Game` and its levels, backgrounds and palette |
| `app/data_structures/bubble_types.py` | The bubble values, their names and how the editor draws them |
| `app/data_structures/trackable_data.py` | Holds an original and a current value, so we know what was modified |
| `app/data_structures/color_structure.py` | Converts colors between Game Gear and RGB |
| `app/file_io/offset.py` | Works out ROM offsets for levels, backgrounds and colors |
| `app/file_io/file_io.py` | `parse_rom` reads bytes from the ROM as a list of hex strings |
| `app/file_io/level_parser.py` | Reads one level and splits its bytes into bubbles |
| `app/file_io/ips.py` | Builds IPS files from changed bytes, and applies them |
| `app/controls/` | One file per UI control. Most extend `section`, which makes the bordered frame |

## Events

| User action | Handler in `EditorApp` | Result |
|---|---|---|
| Opens a ROM | `_on_rom_changed` | Builds a new `Struct_Game` and fills the controls |
| Picks a level | `_on_level_selection` | Shows that level's background and bubbles |
| Picks a background | `_on_bg_selection` | Updates the level in `Struct_Game` |
| Picks a grid size | `_on_cell_size_changed` | Resizes the grid and the window |
| Edits a palette color | `_on_palette_changed` | `palette_selector.py` updates the color in `Struct_Game`, then the bubbles are redrawn |
| Picks a bubble | `_on_bubble_selected` | Sets what the grid paints with |
| Opens a patch | `_show_game` | `patch_loader.py` calls `load_ips_patch`, then everything on screen is refreshed |
| Saves a patch | Handled in `patch_saver.py` | Writes the `.ips`, then applies it to a copy of the ROM to write the `.gg` |
| Paints or erases | `_on_bubble_painted` | Calls `setBubble` on the level in `Struct_Game` |

## Things to know

- **Patches are relative to the loaded ROM.** `getChangedBytes` compares each value with what was first read.
  `load_ips_patch` sets current values only, so the originals still come from the ROM.
- **Loaded patches can change bytes the editor doesn't show.** `other_changes` keeps them so saving doesn't lose them.
- **Levels start at 1.** Use `game.getLevelByIndex(1)` for level 1. `game.levels` is a normal list, so `levels[1]` is level 2.
- **ROM bytes are strings.** `parse_rom` returns values like `"0F"`, not integers.
- **Bubbles are a flat list of 70 hex digits.** The first 68 are the grid. The last 2 are a
  spacer byte that the game skips. It is not bubble data, so don't draw it or change it.
- **Rows alternate 8 and 7 bubbles**, 9 rows in total. The 7-bubble rows are shifted right by half a bubble.
- **Colors are stored low byte first.** The bytes are `GR` then `0B`, but `fromGameGearBytes` takes `0B` first.
- **Change bubbles with `setBubble`.** It copies the list first, so the original stays intact for spotting changes.
- **Picked colors snap to the Game Gear's.** It has 16 steps per channel, so the color shown can differ slightly
  from the one picked.
- **Bubble IDs are not palette positions.** An ID picks a tile, and the tile picks its colors. `bubble_types.py`
  matches them by name, for display only.
