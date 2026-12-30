# What is left to finish

"Finished" means the README abilities work: change bubble layouts, bubble colors and level backgrounds,
then save an IPS file that applies cleanly to the original ROM.

## 1. Check in an emulator
- [x] Does a patched ROM run and show the changed bubbles, backgrounds and colors?
- [x] Is bubble value 09 a random bubble? The loader code suggests it is
- Dev: Yes
- [x] Do the bubble colors in the editor match the game? They are matched by name in `bubble_types.py`
- [x] What are palette colors 10 to 14 used for?
- Dev: Various launcher objects
## 2. Nice to have
- [x] Warn about unsaved changes when closing the editor or opening another ROM
- Dev: Note something I care to do.
