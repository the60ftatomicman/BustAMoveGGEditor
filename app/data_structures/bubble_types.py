"""The bubble values a level can hold, and how the editor shows them."""
from dataclasses import dataclass

EMPTY_BUBBLE = "0"

@dataclass
class BubbleType:
    code: str          # The hex digit stored in the ROM
    name: str
    palette_index: int # Which Struct_Game.palette entry to draw it with. None for empty
    label: str = ""    # Drawn on top, for bubbles that color alone can't identify

# The ROM picks a tile per value, not a color, so palette_index is matched by hand
# from the names in docs/bustamove_gg_RAMROM_notes.md. It only affects the editor.
# D, E (pop animations) and F are left out since no level uses them.
BUBBLE_TYPES = [
    BubbleType("0", "Empty",     None),
    BubbleType("1", "Black",     7),
    BubbleType("2", "Red",       3),
    BubbleType("3", "Yellow",    4),
    BubbleType("4", "Green",     2),
    BubbleType("5", "Purple",    8),
    BubbleType("6", "Orange",    10),
    BubbleType("7", "Blue",      1),
    BubbleType("8", "Grey",      6),
    BubbleType("9", "Random?",   0,  "?"),
    BubbleType("A", "Fire",      13, "F"),
    BubbleType("B", "Water",     9,  "W"),
    BubbleType("C", "Lightning", 4,  "L"),
]
BUBBLE_LOOKUP = {bubble.code: bubble for bubble in BUBBLE_TYPES}
