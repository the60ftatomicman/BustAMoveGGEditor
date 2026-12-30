# What is left to finish

"Finished" means the README abilities work: change bubble layouts, bubble colors and level backgrounds,
then save an IPS file that applies cleanly to the original ROM.

## 1. Check in an emulator
- [x] Does a patched ROM run and show the changed bubbles, backgrounds and colors?
- [ ] Is bubble value 09 a random bubble? The loader code suggests it is
- [ ] Do the bubble colors in the editor match the game? They are matched by name in `bubble_types.py`
- [ ] What are palette colors 10 to 14 used for?

## 2. Nice to have
- [ ] Warn about unsaved changes when closing the editor or opening another ROM
- [ ] Open an existing IPS patch to carry on editing against the original ROM

## 3. Clean up
- [ ] Finish or remove the JSON export. `toJSON` returns an empty template
- [ ] Remove unused code: `load_rom`, and `standard.json` if it stays unused
- [ ] Remove debug prints
- [ ] Add tests for color conversion, level reading and IPS output
