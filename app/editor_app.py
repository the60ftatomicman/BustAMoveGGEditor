"""Main application window for the level editor."""
import tkinter as tk

from app.controls.patch_loader import patch_loader
from app.controls.patch_saver import patch_saver
from app.controls.palette_selector import palette_selector
from app.data_structures.game_structures import Struct_Game
from app.controls.background_selector import background_selector
from app.controls.level_selector import level_selector
from app.controls.rom_selector import rom_selector
from app.controls.gridsize_selector import gridsize_selector,CONST_DEFAULT_CELL_SIZE
from app.controls.bubble_selector import bubble_selector
from app.controls.canvas_grid import Bubble_Canvas

DEFAULT_GRID_ROWS    = 9
DEFAULT_GRID_COLUMNS = 8

ROM_PATH = '.\\roms\\Bust-A-Move (USA).gg'

class EditorApp(tk.Tk):
    """Top-level tkinter application window."""

    def __init__(self):
        super().__init__()
        # Properties
        self.rom_path = ROM_PATH
        self.game = None

        # Build self
        self.title("BustAMove GG Editor")
        self.resizable(False, True)

        # Define the different frames that will hold different controls.
        self.frame_toolbar      = None
        self.frame_canvas       = None

        # Define the controls
        self.rom_select_control = None
        self.cellsize_control   = None
        self.background_control = None
        self.level_control      = None

        self._build_toolbar()
        self._build_canvas()

    def _build_toolbar(self):
        self.frame_toolbar = tk.Frame(self, padx=8, pady=8,borderwidth=2, relief="ridge")
        self.frame_toolbar.grid(row=0,column=0)

        ## Converted over controls
        self.rom_select_control = rom_selector(self.frame_toolbar,cspan=2)
        self.rom_select_control.element_input.bind("<<RomChanged>>",self._on_rom_changed)

        self.level_control = level_selector(parentFrame=self.frame_toolbar,r=1,c=0)
        self.level_control.element.bind("<<ComboboxSelected>>",self._on_level_selection)

        self.background_control = background_selector(parentFrame=self.frame_toolbar,r=1,c=1)
        self.background_control.element.bind("<<ComboboxSelected>>",self._on_bg_selection)

        self.cellsize_control   = gridsize_selector(self.frame_toolbar,r=2,c=0)
        self.cellsize_control.element.bind("<<ComboboxSelected>>", self._on_cell_size_changed)

        self.patch_load_control = patch_loader(self.frame_toolbar,r=3,c=0,get_game=lambda: self.game,on_loaded=self._show_game)
        self.patch_control = patch_saver(self.frame_toolbar,r=3,c=1,get_game=lambda: self.game)

    def _build_canvas(self):
        self.frame_canvas = tk.Frame(self, padx=8, pady=8,borderwidth=2, relief="ridge")
        self.frame_canvas.grid(row=1,column=0,columnspan=2)
        self.palette_control = palette_selector(self.frame_canvas,r=0,c=0)
        self.bubble_control = Bubble_Canvas(
            self.frame_canvas,
            r=0,
            c=1,
            rows=DEFAULT_GRID_ROWS,
            columns=DEFAULT_GRID_COLUMNS,
            cell_size=CONST_DEFAULT_CELL_SIZE,
            on_paint=self._on_bubble_painted
        )
        self.bubble_select_control = bubble_selector(self.frame_canvas,r=0,c=2,on_select=self._on_bubble_selected)
        self._on_bubble_selected(self.bubble_select_control.value)
        self.palette_control.element.bind("<<PaletteChanged>>",self._on_palette_changed)

    def _on_cell_size_changed(self, _event):
        cell_size = self.cellsize_control.value.get()
        self.bubble_control.set_cell_size(cell_size)
        self._refresh_window_size()

    def _refresh_window_size(self):
        """Let the window fit its contents again, even if the user resized it."""
        self.geometry("")

    ##
    ## Input Command Events
    ## 

    def _on_rom_changed(self,_event):
        rp = self.rom_select_control.getRomPath()
        self.game = Struct_Game(rp)

        self.level_control.set_options(self.game.levels)
        self.level_control.on_changed(1)
        self._show_game()

    def _show_game(self):
        """Refresh everything on screen from the game, keeping the selected level."""
        lvl = self.game.getLevelByIndex(self.level_control.value.get())
        self.background_control.on_changed(bgIdx=lvl.getBackgroundCode())
        self.palette_control.set_colors(self.game.palette)
        self.bubble_select_control.set_palette(self.game.palette)
        self._show_level_bubbles()

    def _on_level_selection(self,_event):
        self.level_control.on_changed()
        lvl = self.game.getLevelByIndex(self.level_control.value.get())
        self.background_control.on_changed(bgIdx=lvl.getBackgroundCode())
        self._show_level_bubbles()

    def _show_level_bubbles(self):
        lvl = self.game.getLevelByIndex(self.level_control.value.get())
        self.bubble_control.set_level(lvl.bubbles.data,self.game.palette)

    def _on_bubble_selected(self,code):
        self.bubble_control.current_bubble = code

    def _on_bubble_painted(self,index,code):
        self.game.getLevelByIndex(self.level_control.value.get()).setBubble(index,code)

    def _on_palette_changed(self,_event):
        self.bubble_select_control.set_palette(self.game.palette)
        self._show_level_bubbles()

    def _on_bg_selection(self,_event):
        self.background_control.on_changed()
        if self.game is None: # No ROM loaded yet
            return
        self.game.getLevelByIndex(self.level_control.value.get()).setBackgroundCode(self.background_control.value.get())
