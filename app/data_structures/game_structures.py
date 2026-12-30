from pathlib import Path

from app.file_io.file_io import parse_rom
from app.file_io.ips import build_ips,apply_ips
from app.file_io.offset import UniversalOffset,BackgroundTableOffset,PaletteTableOffset
from app.file_io.level_parser import LevelParse,CONST_LEVEL_HEIGHT,CONST_LEVEL_WIDTH
from app.data_structures.trackable_data import TrackableData
from app.data_structures.color_structure import Colors
#
#
#
class Struct_Palette:
    def __init__(self,offset:UniversalOffset=None,color:Colors=None):
        self.offset     = offset
        self.color      = TrackableData()
        self.color.data = color
#
#
#
class Struct_Background:
    def __init__(self,offset:UniversalOffset=None,bgIdx:int=0):
        self.offset     = offset
        self.bgIdx      = TrackableData()
        self.bgIdx.data = bgIdx #Despite being an IDX, its the hex value you WILL put into the code!

    def isModified(self):
        return self.bgIdx.modified

    def getBGCode(self):
        return self.bgIdx.data

    def setBGCode(self,bgIdx:str=None):
        self.bgIdx.data = bgIdx
        

#   
#
#
LEVEL_BUBBLE_COUNT = 68 # 9 rows, alternating 8 and 7 bubbles

class Struct_Level():
    def __init__(self,index:int=None,offset:UniversalOffset=None,background:Struct_Background=None,bubbles=None):
        # Static Elements
        self.index       = index
        self.offset      = offset
        #Configuraable Elements
        self.bubbles      = TrackableData()
        self.bubbles.data = bubbles
        self.background   = background

    def getBackgroundCode(self):
        return self.background.getBGCode()
    def setBackgroundCode(self,bgIdx:str=None):
        return self.background.setBGCode(bgIdx)

    def setBubble(self,index:int,code:str):
        """Change one bubble. The 2 digits after the grid are a spacer byte, so they can't be set."""
        if not 0 <= index < LEVEL_BUBBLE_COUNT:
            print(f"Struct_Level: bubble index must be 0 -> {LEVEL_BUBBLE_COUNT-1}")
            return
        # Copy the list, otherwise the original value we compare against changes too
        bubbles = list(self.bubbles.data)
        bubbles[index] = code
        self.bubbles.data = bubbles

    def getBubblesAsAsciiDiagram(self):
        bubbles = self.bubbles.data
        result  = "    1 2 3 4 5 6 7 8 \r\n"
        result += "   ----------------\r\n"
        bubIdx = 0
        for y in range(CONST_LEVEL_HEIGHT):
            row = f"{y+1} | "
            rowlen = CONST_LEVEL_WIDTH
            if y % 2 == 1:
                row += " "
                spacer = " "
                rowlen = CONST_LEVEL_WIDTH - 1
            else:
                row += ""
                spacer = " "
                rowlen = CONST_LEVEL_WIDTH

            for x in range(rowlen):
                if bubIdx <= len(bubbles):
                    row += f"{bubbles[bubIdx]}{spacer}"
                    bubIdx += 1
                else:
                    row += f"?{spacer}"
            result += row + "\r\n"
        result += "   ----------------"
        return result
    
    def __str__(self):
        rt  = f"---- Level [{self.index}]"
        rt += f"\r\nBackground(Offset: [{self.background.offset.getHex()}] Modified? {self.background.bgIdx.modified}): [{self.background.bgIdx.data}]"
        rt += f"\r\n   Bubbles(Offset: [{self.offset.getHex()}] Modified? {self.bubbles.modified}): [{self.bubbles.data}]"
        return rt
#
# 
#
LEVEL_MIN = 1
LEVEL_MAX = 99
BACKGROUND_MIN = 1
BACKGROUND_MAX = 16

class Struct_Game():
    def __init__(self,rom_path:str=None):
        self.rom_path    = rom_path
        self.levels      = []
        self.palette     = []
        self.backgrounds = [] 
        self.other_changes = {} # From a loaded patch, for bytes the editor doesn't show
        self._setBackgrounds()
        self._setPalette()
        self._setLevels()
        
#
# Levels
#
    def _setLevels(self):
        self.levels = []
        for lvlidx in range(LEVEL_MIN,LEVEL_MAX+1):
            parsedLevel = LevelParse(rompath=self.rom_path,lvlIdx=lvlidx)
            #TODO -- i hate im doing a parse direct here but the BG values are that easy....
            bgOffset = BackgroundTableOffset(index=lvlidx)
            parsedBG = parse_rom(self.rom_path,start=bgOffset.getHex(),distance=bgOffset.CONST_OFFSET_BG_LENGTH)
            structBG = Struct_Background(bgOffset,parsedBG[0])
            self.levels.append(Struct_Level(index=lvlidx,offset=parsedLevel.offset,background=structBG,bubbles=parsedLevel.bubbles))

    def getLevelByIndex(self,index:int=1)->Struct_Level:
        if not LEVEL_MIN <= index <= LEVEL_MAX:
            print(f"Struct_Game: to get a level, use {LEVEL_MIN} -> {LEVEL_MAX}")
            return None
        else:
            return self.levels[index-1]
#
# Backgrounds
#
    def _setBackgrounds(self):
        for i in range(16):
            self.backgrounds.append(f"{i:02X}")
#
# Palettes
#
    def _setPalette(self):
        self.palette = []
        for i in range(1, 15):
            paletteOffset = PaletteTableOffset(i)
            parsedPalette = parse_rom(self.rom_path,start=paletteOffset.getHex(),distance=paletteOffset.CONST_OFFSET_PL_LENGTH)
            color = Colors()
            color.fromGameGearBytes(parsedPalette[1],parsedPalette[0])
            struct = Struct_Palette(paletteOffset,color)
            self.palette.append(struct)
        
#
#
#
    def __str__(self):
        rt  = f"ROM [{self.rom_path}]"
        rt += f"\r\nCounts: Levels [{len(self.levels)}] Backgrounds: [{len(self.backgrounds)}] "
        rt += f"\r\nBackgrounds: [{self.backgrounds}]"
        rt += f"\r\nPalette: [{self.palette}]"
        rt += f"\r\nLevels are TOO verbose to list!"
        return rt

    def getChangedBytes(self) -> dict:
        """Every byte that differs from the loaded ROM, as {rom offset: new byte value}."""
        changes = dict(self.other_changes)
        def compare(offset:UniversalOffset,original:str,current:str):
            for i, (old, new) in enumerate(zip(bytes.fromhex(original), bytes.fromhex(current))):
                if old != new:
                    changes[offset.getInt() + i] = new

        for level in self.levels:
            background = level.background
            compare(background.offset, background.bgIdx.original, background.bgIdx.data)
            # Only the bubbles, not the spacer byte that follows them
            compare(level.offset,
                    "".join(level.bubbles.original[:LEVEL_BUBBLE_COUNT]),
                    "".join(level.bubbles.data[:LEVEL_BUBBLE_COUNT]))
        for entry in self.palette:
            compare(entry.offset, "".join(entry.color.original.toGGTuple()), "".join(entry.color.data.toGGTuple()))
        return changes

    def load_ips_patch(self,patch:bytes):
        """
        Replace all current edits with the ones in a patch. The original values stay those
        of the loaded ROM. Raises ValueError or OSError, before changing anything, if it can't.
        """
        rom      = Path(self.rom_path).read_bytes()
        patched  = apply_ips(rom, patch)
        editable = set()
        def read(offset:UniversalOffset,length:int) -> str:
            start = offset.getInt()
            editable.update(range(start, start + length))
            return patched[start:start+length].hex().upper()

        for level in self.levels:
            level.setBackgroundCode(read(level.background.offset, 1))
            spacer = level.bubbles.original[LEVEL_BUBBLE_COUNT:]
            level.bubbles.data = list(read(level.offset, LEVEL_BUBBLE_COUNT // 2)) + spacer
        for entry in self.palette:
            color_bytes = read(entry.offset, 2)
            color = Colors()
            color.fromGameGearBytes(color_bytes[2:], color_bytes[:2])
            entry.color.data = color
        # Keep everything else in the patch, so that saving doesn't lose it
        self.other_changes = {
            i: new for i, (old, new) in enumerate(zip(rom, patched)) if old != new and i not in editable
        }

    def to_ips_patch(self) -> bytes:
        return build_ips(self.getChangedBytes())
