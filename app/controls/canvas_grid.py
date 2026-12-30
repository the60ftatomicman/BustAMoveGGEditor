"""The bubble grid for the selected level.

Rows alternate between 8 and 7 bubbles, and the 7-bubble rows are indented by
half a cell. Bubbles are kept as one flat list, in the same order as the ROM.
"""
import tkinter as tk

from app.controls.section import section
from app.data_structures.bubble_types import BUBBLE_LOOKUP, EMPTY_BUBBLE

UNKNOWN_BUBBLE_COLOR = "#888888"

def draw_bubble(canvas:tk.Canvas,x:int,y:int,size:int,code:str,palette:list,tag:str):
    """Draw one bubble with its top left corner at x,y. Empty bubbles draw nothing."""
    if code == EMPTY_BUBBLE:
        return
    bubble = BUBBLE_LOOKUP.get(code)
    color  = UNKNOWN_BUBBLE_COLOR
    label  = code if bubble is None else bubble.label
    if bubble is not None and bubble.palette_index < len(palette):
        color = palette[bubble.palette_index].color.data.toRGBHEX()
    canvas.create_oval(x+1, y+1, x+size-1, y+size-1, fill=color, outline="#FFFFFF", tags=tag)
    if label:
        # Pick black or white text, whichever is easier to read on this color
        r, g, b    = (int(color[i:i+2], 16) for i in (1, 3, 5))
        text_color = "#000000" if (r*299 + g*587 + b*114) / 1000 > 128 else "#FFFFFF"
        # A negative font size is in pixels rather than points
        canvas.create_text(x+size/2, y+size/2, text=label, fill=text_color, font=("TkDefaultFont", -max(6, size*6//10), "bold"), tags=tag)

class Bubble_Canvas(section):
    """Left click or drag paints the current bubble. Right click or drag erases."""
    CELL_COLOR       = "#000000"
    OUTLINE_COLOR    = "#6B015D"
    BACKGROUND_COLOR = "#333333"

    def __init__(self,parentFrame:tk.Frame=None,r:int=0,c:int=0,rows:int=9,columns:int=8,cell_size:int=24,on_paint=None):
        super().__init__(name=self.__class__.__name__,parentFrame=parentFrame,r=r,c=c)
        self.rows           = rows
        self.columns        = columns
        self.cell_size      = cell_size
        self.on_paint       = on_paint # Called with (bubble index, bubble code)
        self.bubbles        = []       # Empty until a level is shown
        self.palette        = []
        self.current_bubble = EMPTY_BUBBLE

        self.element = tk.Canvas(self.frame, highlightthickness=0, bg=self.BACKGROUND_COLOR)
        self.element.grid(row=0, column=0, padx=(0, 8))
        for event in ("<Button-1>", "<B1-Motion>"):
            self.element.bind(event, lambda e: self._paint_at(e.x, e.y, self.current_bubble))
        for event in ("<Button-3>", "<B3-Motion>"):
            self.element.bind(event, lambda e: self._paint_at(e.x, e.y, EMPTY_BUBBLE))
        self._draw()

    def set_level(self,bubbles:list,palette:list):
        self.bubbles = list(bubbles)
        self.palette = palette
        self._draw()

    def set_cell_size(self,cell_size:int):
        self.cell_size = cell_size
        self._draw()

    def _row_columns(self,row:int):
        return self.columns if row % 2 == 0 else self.columns - 1

    def _row_offset(self,row:int):
        return 0 if row % 2 == 0 else self.cell_size // 2

    def _index(self,row:int,col:int):
        """Position in the flat bubble list. Every two rows hold 8 + 7 bubbles."""
        return (row // 2) * (2 * self.columns - 1) + (row % 2) * self.columns + col

    def _draw(self):
        self.element.delete("all")
        self.element.config(width=self.columns * self.cell_size, height=self.rows * self.cell_size)
        for row in range(self.rows):
            for col in range(self._row_columns(row)):
                x = self._row_offset(row) + col * self.cell_size
                y = row * self.cell_size
                self.element.create_rectangle(x, y, x+self.cell_size, y+self.cell_size, fill=self.CELL_COLOR, outline=self.OUTLINE_COLOR)
                self._draw_bubble(row, col)

    def _draw_bubble(self,row:int,col:int):
        index = self._index(row, col)
        tag   = f"bubble{index}"
        self.element.delete(tag)
        if index < len(self.bubbles):
            x = self._row_offset(row) + col * self.cell_size
            draw_bubble(self.element, x, row * self.cell_size, self.cell_size, self.bubbles[index], self.palette, tag)

    def _paint_at(self,x:int,y:int,code:str):
        row = y // self.cell_size
        if not 0 <= row < self.rows:
            return
        col = (x - self._row_offset(row)) // self.cell_size
        if not 0 <= col < self._row_columns(row):
            return
        index = self._index(row, col)
        if index >= len(self.bubbles) or self.bubbles[index] == code:
            return # No level loaded, or nothing to change
        self.bubbles[index] = code
        self._draw_bubble(row, col)
        if self.on_paint is not None:
            self.on_paint(index, code)
