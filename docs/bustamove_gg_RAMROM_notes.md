# Quick reference #
All of these were checked against `Bust-A-Move (USA).gg` (262144 bytes).

| Data | ROM file offset | Bank:address | Layout |
|---|---|---|---|
| Level layouts | `0x3D59B` | `0F:959B` | 35 bytes per level, level 1 first |
| Background per level | `0x0392B` | `_DATA_392B_` | 1 byte per level |
| Bubble palette | `0x3E3A5` | `0F:A3A5` | 14 colors, 2 bytes each |

- Level N layout     = `0x3D59B + (N-1) * 35`
- Level N background = `0x0392B + (N-1)`
- Color N            = `0x3E3A5 + (N-1) * 2`

The rest of this file is the working notes behind those numbers.

# Level index and backgrounds #
RAM:C105 = level index (confirmed)

_DATA_392B_ == background table.
00 == Granite blocks
01 == Starry sky
02 == Bubbles
03 == Cave
04 == Trees / Forest
05 == Stained Glass / Cathedral
06 ==  purple planet / cityscape?
07 == Ocean
08 == Egyptian ruins
09 == between two trees
0A == Flower field
0B == Inside barn with candles
0C == palatial steps
0D == Clocks
0E == Gears and Chains
0F == roses (Challenge Mode)
10 or greater == broken

How the table reads, counting the first byte as level 1 (this is what the editor does):

| Levels | Background |
|---|---|
| 1-8 | 00 |
| 9-15 | 04 |
| 16-22 | 02 |
| 23-29 | 03 |
| 30-36 | 08 |
| 37-43 | 05 |
| 44-50 | 07 |
| 51-57 | 0E |
| 58-64 | 09 |
| 65-71 | 0B |
| 72-78 | 0A |
| 79-85 | 0D |
| 86-92 | 06 |
| 93-99 | 01 |
| 100 | 0C |

The first group being 8 long is not an off-by-one. C105 counts from 0, and the game uses the same C105 value to
index this table (code at 38E6) and the level pointer table (code at 43AC). So level 8 is background 00.

# How graphics and ball data are stored #
everything from $A9 - $FF in the VDP are where we store the actual live layout of the map. These are dynamically created

_LABEL_31A_  - clears level

RAM D040 --- here is where we point the HL to outi and load our ball data

Who writes to d040?
a ton! but _LABEL_4C02 looks like it loads it with the data we WANT
TWIST! C400 == our true UNFILTERED ram location for the level layout. C4xx byte rows use the 15 bytes of the row to represent a level row. the 16th byte is skipped.
The index of the balls below do NOT map to the palette colors directly. but rather the tiles in the sprite index.
00 = empty
01 = black
02 = red
03 = yellow
04 = green
05 = purple
06 = orange
07 = blue
08 = light grey
09 = green again
0A = fire
0B = water
0C = lightening
0D = pop animation 1
0E = pop animation 2
0F = some gem looking one that never pops


_LABEL_43D2_ == we write the spheres out to c400 here.
we do so on the line under the call to _LABEL_44D2_.

We move the DE pointer to _RAM_C400_ under _LABEL_43AC_ so presummably this is important.


SHAZAM!
the _LABEL_43D2_ label is the importabt one. above all of the RRCA calls, we load the balls 2 at a time. High and low nibble == first than second ball.

9598 --- first ball I see loaded. is it 22? can I adjust it to say... 33?

YES!!!! AT 0F:959B (3D59B) we we see level one. THIS IS THE ANSWER!!!

Every level has 34 bytes of bubbles, 2 per byte, high nibble first. That is 68 bubbles: 9 rows alternating
8,7,8,7,8,7,8,7,8. One extra byte sits between levels, which is why they are 35 bytes apart.

CORRECTION: these notes used to say a level loads until it sees FF. The loader at _LABEL_43AC_ shows otherwise:
- It looks up the level in a pointer table at 454A (ROM 0x454A). Each entry is 3 bytes: bank, address low,
  address high. The index is C105, which is 0 for level 1.
- It skips the first byte the pointer lands on. Level 1's pointer is 0F:959A, so its bubbles start at 0F:959B.
- It then reads a fixed number of bytes: (8 + 7) twice, then 4, for 34 in total. It never compares against FF.
- So the FF after level 1 is really the skipped byte in front of level 2. The loader ignores its value.

Pointers for levels 1-99 are all exactly 35 bytes apart. Two other entries point elsewhere:
- index 99 (level 100, the boss) = 0C:BFCD (ROM 0x33FCD)
- index 100 = 0F:956C (ROM 0x3D56C), used when RAM C0F4 is 4

Value 09 looks like a "random bubble": _LABEL_44D2_ swaps it for another value while loading. Not tested in game.

Only bubble values 0 to C are used in the 99 levels.

Level 1:

$22 $33 $77 $44 $22 
$33 $77 $47 $74 $42
$23 $37 $44 $22 $33 
$00 $00 $00 $00 $00 
$00 $00 $00 $00 $00 
$00 $00 $00 $00 $00 
$00 $00 $00 $00 $FF



_LABEL_427_ = we dynamically set the VDP tile
    -> _LABEL_81B_  = label before 427
    -> _LABEL_4CCF_ = label before 81B
    -> _LABEL_47C9_ = label before 4ccF
        -> here we have a ton of aRAM checks
        -> the _RAM_D40_ spot doesn't control ball type


----------- Palette hunt -------
memory address 23,24 make our blue ball.
under _LABEL_3D5_ this is done
starting at 0F:A3A5 (3E3A5) --- the 5 bytes before it, from A3A0, are all 00
we read furthest bit than closest. it's backwards.
it's 28 bytes (14 colors), so lets map it out.
bytes 1-0 (0F:A3A6-0F:A3A5)   = white for scoreboard and orb accent
bytes 3-2 (0F:A3A8-0F:A3A7)   = BLUE for our orb
bytes 5-4 (0F:A3AA-0F:A3A9)   = GREEN for our orb and bub
bytes 7-6 (0F:A3AC-0F:A3AB)   = RED for our orb
bytes 9-8 (0F:A3AE-0F:A3AD)   = Yellow for our orb
bytes 11-10 (0F:A3B0-0F:A3AF) = Bronze for machine
bytes 13-12 (0F:A3B2-0F:A3B1) = Light Grey Orb
bytes 15-14 (0F:A3B4-0F:A3B3) = Dark Grey Orb
bytes 17-16 (0F:A3B6-0F:A3B5) = Purple Orb
bytes 19-18 to 27-26 (0F:A3B7-0F:A3C0) = 5 more colors, use not identified yet (see table below)

RGB mapping
B1 B2
00 00
GR 0B

Each channel is 4 bits. For 8 bit RGB, multiply by 17 (F -> 255). In the table, FFF etc is in B,G,R order.

 1   2  
        bgr
$FF $0F FFF = WHITE
$00 $0F F00 = BLUE
$E0 $00 0E0 = GREEN
$0F $00 00F = RED
$EF $00 0EF = YELLOW
$BF $03 3BF 
$BB $0B BBB 
$55 $05 555 
$0A $0F F0A = PURPLE
$90 $0F F90 
$7F $00 07F = ORANGE
$59 $01 159 
$A0 $00 0A0 
$5D $00 05D = DARK ORANGE (was mislabelled PURPLE)
