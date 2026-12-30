"""Lets the user pick which bubble to paint with."""
import tkinter as tk

from app.controls.canvas_grid import draw_bubble
from app.controls.section import section
from app.data_structures.bubble_types import BUBBLE_TYPES

ROW_HEIGHT     = 22
BUBBLE_SIZE    = 18
SELECTOR_WIDTH = 100
DEFAULT_BUBBLE = "2"

class bubble_selector(section):
    def __init__(self,parentFrame:tk.Frame=None,r:int=0,c:int=0,on_select=None):
        super().__init__(name=self.__class__.__name__,parentFrame=parentFrame,r=r,c=c)
        self.on_select = on_select # Called with the bubble code
        self.value     = DEFAULT_BUBBLE
        self.palette   = []

        tk.Label(self.frame, text="Bubble").grid(row=0, column=0)
        self.element = tk.Canvas(self.frame, width=SELECTOR_WIDTH, height=ROW_HEIGHT * len(BUBBLE_TYPES), highlightthickness=0)
        self.element.grid(row=1, column=0)
        self.element.bind("<Button-1>", self._on_click)
        self._draw()

    def set_palette(self,palette:list):
        self.palette = palette
        self._draw()

    def _draw(self):
        self.element.delete("all")
        for i, bubble in enumerate(BUBBLE_TYPES):
            y = i * ROW_HEIGHT
            if bubble.code == self.value:
                self.element.create_rectangle(0, y, SELECTOR_WIDTH - 1, y + ROW_HEIGHT - 1, fill="#CCE4FF", outline="#0066CC")
            draw_bubble(self.element, 3, y + 2, BUBBLE_SIZE, bubble.code, self.palette, "bubble")
            self.element.create_text(28, y + ROW_HEIGHT / 2, text=bubble.name, anchor="w", fill="#000000")

    def _on_click(self,event):
        row = event.y // ROW_HEIGHT
        if not 0 <= row < len(BUBBLE_TYPES):
            return
        self.value = BUBBLE_TYPES[row].code
        self._draw()
        if self.on_select is not None:
            self.on_select(self.value)
