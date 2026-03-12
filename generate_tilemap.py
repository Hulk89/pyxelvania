#!/usr/bin/env python3
"""
Tilemap expansion script for Pyxelvania.
Serpentine layout - all rooms connect through side walls (DOOR_R/DOOR_L pairs).

Layout (each room 16 wide, 14 tall unless noted):
  Row A (y=82-95,  going RIGHT): Connector -> A1 -> A2 -> A3 -> A4 -> Boss1 -> Turn1
  Row B (y=96-109, going LEFT):  Turn1 -> C1 -> C2 -> C3 -> C4 -> Boss2 -> Turn2
  Row C (y=110-123,going RIGHT): Turn2 -> E1 -> E2 -> E3 -> E4 -> MidBoss -> Final

  Turn1 (x=200-215, y=82-109, h=28): connects Row A to Row B
  Turn2 (x=104-119, y=96-123, h=28): connects Row B to Row C
"""

import zipfile
import os
import shutil
import toml

# === TILE CONSTANTS ===
BLANK = (0, 0)
WALL = (0, 2)
FLOOR = (1, 3)
SLIDE = (1, 2)
LOCKED = (3, 3)
DOOR_R = (4, 3)
DOOR_L = (5, 3)

LAVA = (0, 7)
SPIKE = (1, 7)
SPRING = (2, 7)
BREAKABLE = (3, 7)
ICE = (4, 7)

ITEM_KEY = (2, 2)
ITEM_HEART = (2, 5)
ITEM_CKPT = (2, 4)
ITEM_SLIDE = (0, 5)
ITEM_DBJMP = (1, 5)
ITEM_MAGIC = (4, 4)
ITEM_ENDGAME = (0, 6)
ITEM_WALLJUMP = (1, 6)
ITEM_DASH = (2, 6)
ITEM_DOWNATTACK = (7, 5)
ITEM_DMGUP = (7, 6)
ITEM_SHIELD = (5, 6)

NPC_1 = (6, 2)
NPC_2 = (6, 3)

ENEMY_1 = (5, 0)
ENEMY_2 = (5, 1)
ENEMY_3 = (7, 0)
ENEMY_4 = (7, 1)
ENEMY_FLYER = (6, 0)
ENEMY_SHOOTER = (6, 1)
ENEMY_CHARGER = (2, 3)
ENEMY_JUMPER = (3, 4)
ENEMY_SHIELDER = (4, 2)
ENEMY_BOSS1 = (5, 4)
ENEMY_BOSS2 = (5, 5)


class TileGrid:
    def __init__(self):
        self.tiles = {}

    def set(self, x, y, tile):
        if 0 <= x < 256 and 0 <= y < 256:
            self.tiles[(x, y)] = tile

    def get(self, x, y):
        return self.tiles.get((x, y), BLANK)

    def fill_rect(self, x, y, w, h, tile):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, tile)

    def hline(self, x, y, length, tile):
        for xx in range(x, x + length):
            self.set(xx, y, tile)

    def vline(self, x, y, length, tile):
        for yy in range(y, y + length):
            self.set(x, yy, tile)

    def room_box(self, x, y, w, h):
        self.hline(x, y, w, WALL)
        self.hline(x, y + h - 1, w, WALL)
        self.vline(x, y, h, WALL)
        self.vline(x + w - 1, y, h, WALL)

    def door_pair(self, x, y):
        """Place DOOR_R at (x,y) and DOOR_L at (x+1,y). x = right wall of left room."""
        self.set(x, y, DOOR_R)
        self.set(x + 1, y, DOOR_L)

    def platform(self, x, y, length, tile=FLOOR):
        self.hline(x, y, length, tile)

    def load_existing(self, rows_data):
        for y, row in enumerate(rows_data):
            for i in range(0, len(row) - 1, 2):
                tx, ty = row[i], row[i + 1]
                x = i // 2
                if (tx, ty) != BLANK:
                    self.set(x, y, (tx, ty))

    def to_rows(self):
        if not self.tiles:
            return [[0]]
        max_y = max(y for (x, y) in self.tiles)
        rows = []
        for y in range(max_y + 1):
            row_tiles = [(x, t) for (xx, yy), t in self.tiles.items()
                         if yy == y for x in [xx]]
            if not row_tiles:
                rows.append([0])
                continue
            max_x = max(x for x, t in row_tiles)
            row = []
            for x in range(max_x + 1):
                t = self.tiles.get((x, y), BLANK)
                row.extend([t[0], t[1]])
            row.append(0)
            rows.append(row)
        return rows


def make_room(grid, rx, ry, rw, rh):
    """Build room box with floor on row rh-2."""
    grid.room_box(rx, ry, rw, rh)
    grid.hline(rx + 1, ry + rh - 2, rw - 2, FLOOR)


# ======================================================================
# ROW A: y=82-95 (h=14), going RIGHT from x=104
# ======================================================================

def build_connector(grid):
    """Connector room (x=104-119, y=82-95). Links existing map to expansion."""
    make_room(grid, 104, 82, 16, 14)
    # Door from existing map at row 86
    grid.set(103, 86, DOOR_R)
    grid.set(104, 86, DOOR_L)

    # Platforms to traverse
    grid.platform(107, 86, 4)
    grid.platform(112, 89, 4)
    grid.platform(107, 91, 5)

    # NPC hint
    grid.set(108, 85, NPC_2)

    # Checkpoint
    grid.set(113, 93, ITEM_CKPT)

    # Door right to A1
    grid.door_pair(119, 88)


def build_a1(grid):
    """Room A1: Forest entry (x=120-135, y=82-95)."""
    make_room(grid, 120, 82, 16, 14)

    grid.platform(122, 87, 5)
    grid.platform(128, 90, 4)
    grid.platform(123, 92, 6)

    grid.set(125, 86, ENEMY_1)
    grid.set(130, 89, ENEMY_2)
    grid.set(122, 93, ITEM_HEART)

    grid.door_pair(135, 88)


def build_a2(grid):
    """Room A2: Key room (x=136-151, y=82-95)."""
    make_room(grid, 136, 82, 16, 14)

    grid.platform(138, 86, 6)
    grid.platform(144, 89, 5)
    grid.platform(139, 91, 8)

    grid.set(141, 85, ENEMY_JUMPER)
    grid.set(146, 88, ENEMY_1)
    grid.set(142, 90, ENEMY_2)

    # KEY
    grid.set(148, 85, ITEM_KEY)
    grid.set(138, 93, ITEM_CKPT)

    grid.door_pair(151, 88)


def build_a3(grid):
    """Room A3: Platforming challenge (x=152-167, y=82-95)."""
    make_room(grid, 152, 82, 16, 14)

    # Spike floor sections
    grid.hline(154, 93, 4, SPIKE)
    grid.hline(161, 93, 4, SPIKE)

    # Platforms over spikes
    grid.platform(154, 89, 3)
    grid.platform(159, 87, 3)
    grid.platform(163, 90, 3)
    grid.platform(156, 91, 4)

    grid.set(165, 92, SPRING)
    grid.set(159, 86, ENEMY_FLYER)
    grid.set(163, 89, ENEMY_1)
    grid.set(160, 86, ITEM_HEART)

    grid.door_pair(167, 88)


def build_a4(grid):
    """Room A4: Locked gate + pre-boss (x=168-183, y=82-95)."""
    make_room(grid, 168, 82, 16, 14)

    # Locked tile blocking path (will be overridden in place_all_doors)
    grid.set(182, 88, LOCKED)

    grid.platform(170, 87, 5)
    grid.platform(176, 90, 5)
    grid.set(173, 93, ENEMY_CHARGER)
    grid.set(179, 93, ENEMY_2)
    grid.set(181, 89, ITEM_DMGUP)
    grid.set(170, 93, ITEM_CKPT)

    # Hearts before boss
    grid.set(172, 86, ITEM_HEART)
    grid.set(176, 86, ITEM_HEART)

    # NPC warning
    grid.set(178, 93, NPC_1)

    # Door right to Boss1 (blocked by LOCKED)
    grid.door_pair(183, 90)


def build_boss1(grid):
    """Boss1 Arena (x=184-199, y=82-95)."""
    make_room(grid, 184, 82, 16, 14)

    # Flat arena
    grid.platform(187, 88, 4)
    grid.platform(193, 86, 4)

    # BOSS1
    grid.set(193, 93, ENEMY_BOSS1)

    # Lava hazards
    grid.set(185, 93, LAVA)
    grid.set(186, 93, LAVA)
    grid.set(197, 93, LAVA)
    grid.set(198, 93, LAVA)

    # Door right to Turn1
    grid.door_pair(199, 88)


def build_turn1(grid):
    """
    Turn1: tall room (x=200-215, y=82-109, h=28).
    Top half = Boss1 reward (wall_jump).
    Bottom half connects to Row B.
    """
    make_room(grid, 200, 82, 16, 28)
    # Override: add a mid-level floor
    grid.hline(201, 93, 14, FLOOR)

    # Top section: reward
    grid.set(207, 92, ITEM_WALLJUMP)
    grid.set(210, 92, ITEM_SHIELD)
    grid.set(213, 92, ITEM_CKPT)

    # Bottom section: descent platforms (need wall_jump to go back up)
    grid.platform(203, 97, 4)
    grid.platform(209, 100, 4)
    grid.platform(203, 103, 4)
    grid.platform(209, 106, 4)

    grid.set(211, 99, ENEMY_FLYER)
    grid.set(205, 102, ENEMY_FLYER)
    grid.set(205, 107, ITEM_HEART)

    # Door left at Row B level to C1
    grid.door_pair(199, 103)
    # Fix: this puts DOOR_R at 199 and DOOR_L at 200.
    # But Turn1's left wall is at x=200. We need the door on left wall.
    # For Row B rooms going LEFT, C1 is at x=184-199. Its RIGHT wall is x=199.
    # So DOOR_R at (199,103) is C1's right wall, DOOR_L at (200,103) is Turn1's left wall. Correct!


# ======================================================================
# ROW B: y=96-109 (h=14), going LEFT from Turn1
# ======================================================================

def build_c1(grid):
    """Room C1: Ice intro (x=184-199, y=96-109). Needs wall_jump."""
    make_room(grid, 184, 96, 16, 14)

    # Wall jump shaft on right side
    grid.vline(196, 98, 4, WALL)
    grid.vline(196, 104, 4, WALL)

    # Platforms requiring wall_jump
    grid.platform(186, 100, 3)
    grid.platform(192, 98, 3)
    grid.platform(186, 103, 3)
    grid.platform(192, 106, 3)

    grid.set(194, 97, ENEMY_FLYER)
    grid.set(188, 102, ENEMY_3)
    grid.set(186, 107, ITEM_HEART)

    # Door left to C2
    grid.door_pair(183, 103)


def build_c2(grid):
    """Room C2: Ice puzzle (x=168-183, y=96-109)."""
    make_room(grid, 168, 96, 16, 14)

    # Ice floor
    grid.hline(169, 107, 14, ICE)

    # Ice platforms
    grid.platform(170, 101, 4, ICE)
    grid.platform(177, 99, 4, ICE)

    grid.set(174, 106, ENEMY_JUMPER)
    grid.set(179, 106, ENEMY_3)

    # Spikes under ice
    grid.hline(172, 108, 3, SPIKE)

    grid.door_pair(167, 103)


def build_c3(grid):
    """Room C3: Shooter gallery + key (x=152-167, y=96-109)."""
    make_room(grid, 152, 96, 16, 14)

    grid.platform(154, 100, 4)
    grid.platform(160, 98, 4)
    grid.platform(155, 103, 6)

    grid.set(157, 99, ENEMY_SHOOTER)
    grid.set(163, 97, ENEMY_SHOOTER)

    # KEY
    grid.set(162, 102, ITEM_KEY)
    grid.set(154, 107, ITEM_CKPT)

    grid.door_pair(151, 103)


def build_c4(grid):
    """Room C4: Lock + Boss2 pre-room (x=136-151, y=96-109)."""
    make_room(grid, 136, 96, 16, 14)

    # Locked tile inside room near left wall
    grid.set(137, 103, LOCKED)

    grid.platform(138, 101, 5)
    grid.platform(144, 103, 5)

    grid.set(141, 107, ENEMY_CHARGER)
    grid.set(148, 107, ENEMY_SHIELDER)
    grid.set(146, 102, ITEM_DMGUP)

    # Hearts before boss
    grid.set(139, 100, ITEM_HEART)
    grid.set(142, 100, ITEM_HEART)
    grid.set(145, 100, ITEM_SHIELD)
    grid.set(148, 107, ENEMY_SHIELDER)
    grid.set(138, 107, ITEM_CKPT)

    # Door left to Boss2 (blocked by LOCKED)
    grid.door_pair(135, 103)


def build_boss2(grid):
    """Boss2 Arena (x=120-135, y=96-109)."""
    make_room(grid, 120, 96, 16, 14)

    # Arena platforms
    grid.platform(123, 102, 4)
    grid.platform(129, 100, 4)

    # Breakable walls
    grid.set(124, 106, BREAKABLE)
    grid.set(125, 106, BREAKABLE)
    grid.set(130, 106, BREAKABLE)
    grid.set(131, 106, BREAKABLE)

    # BOSS2
    grid.set(129, 107, ENEMY_BOSS2)

    # Spike hazards
    grid.hline(121, 107, 3, SPIKE)
    grid.hline(132, 107, 3, SPIKE)

    # Door left to Turn2
    grid.door_pair(119, 103)


def build_turn2(grid):
    """
    Turn2: tall room (x=104-119, y=96-123, h=28).
    Top half = Boss2 reward (dash).
    Bottom half connects to Row C.
    """
    make_room(grid, 104, 96, 16, 28)
    # Mid-level floor
    grid.hline(105, 109, 14, FLOOR)

    # Top section: reward
    grid.set(111, 108, ITEM_DASH)
    grid.set(113, 108, ITEM_HEART)
    grid.set(115, 108, ITEM_CKPT)
    grid.set(107, 108, NPC_2)

    # Bottom section: descent
    grid.platform(106, 113, 4)
    grid.platform(112, 116, 4)
    grid.platform(106, 119, 4)
    grid.platform(112, 121, 4)

    grid.set(113, 115, ENEMY_FLYER)
    grid.set(107, 118, ENEMY_FLYER)
    grid.set(107, 121, ITEM_HEART)

    # Door right at Row C level to E1
    grid.door_pair(119, 117)


# ======================================================================
# ROW C: y=110-123 (h=14), going RIGHT from Turn2
# ======================================================================

def build_e1(grid):
    """Room E1: Dash tutorial (x=120-135, y=110-123)."""
    make_room(grid, 120, 110, 16, 14)

    # Breakable walls to dash through
    grid.vline(126, 112, 4, BREAKABLE)
    grid.vline(131, 112, 4, BREAKABLE)

    # Enemies behind walls
    grid.set(128, 121, ENEMY_4)
    grid.set(133, 121, ENEMY_3)

    grid.set(122, 121, ITEM_CKPT)

    grid.door_pair(135, 117)


def build_e2(grid):
    """Room E2: Spike dash run (x=136-151, y=110-123)."""
    make_room(grid, 136, 110, 16, 14)

    # Spike floor - must dash across
    grid.hline(137, 121, 3, SPIKE)
    grid.hline(142, 121, 3, SPIKE)
    grid.hline(147, 121, 3, SPIKE)

    # Small safe spots
    grid.platform(140, 119, 2)
    grid.platform(145, 119, 2)

    grid.set(141, 115, ENEMY_FLYER)
    grid.set(147, 115, ENEMY_FLYER)

    # KEY
    grid.set(149, 118, ITEM_KEY)
    grid.set(137, 121, ITEM_CKPT)

    grid.door_pair(151, 117)


def build_e3(grid):
    """Room E3: Charger gauntlet (x=152-167, y=110-123)."""
    make_room(grid, 152, 110, 16, 14)

    grid.platform(156, 116, 6)
    grid.platform(154, 119, 6)

    grid.set(158, 115, ENEMY_CHARGER)
    grid.set(156, 118, ENEMY_CHARGER)
    grid.set(164, 121, ENEMY_SHIELDER)
    grid.set(160, 118, ITEM_HEART)

    grid.door_pair(167, 117)


def build_e4(grid):
    """Room E4: Lock + mid-boss prep (x=168-183, y=110-123)."""
    make_room(grid, 168, 110, 16, 14)

    # Locked tile inside room near right wall
    grid.set(182, 117, LOCKED)

    grid.set(172, 121, ENEMY_JUMPER)
    grid.set(178, 121, ENEMY_SHOOTER)

    grid.platform(171, 116, 4)
    grid.platform(177, 118, 4)

    grid.set(180, 117, ITEM_SHIELD)
    grid.set(170, 121, ITEM_CKPT)
    grid.set(175, 121, ITEM_HEART)
    grid.set(179, 121, ITEM_HEART)
    grid.set(173, 121, NPC_1)

    grid.door_pair(183, 119)


def build_midboss(grid):
    """Mid-boss room (x=184-199, y=110-123). Reward: down_attack."""
    make_room(grid, 184, 110, 16, 14)

    # Arena
    grid.platform(187, 116, 4)
    grid.platform(193, 114, 4)

    # Re-use Boss1 as mid-boss
    grid.set(193, 121, ENEMY_BOSS1)

    # Lava edges
    grid.set(185, 121, LAVA)
    grid.set(186, 121, LAVA)
    grid.set(197, 121, LAVA)
    grid.set(198, 121, LAVA)

    grid.door_pair(199, 117)


def build_final(grid):
    """Final room (x=200-215, y=110-123). Reward + endgame."""
    make_room(grid, 200, 110, 16, 14)

    # DOWN ATTACK reward at entrance
    grid.set(202, 121, ITEM_DOWNATTACK)
    grid.set(204, 121, ITEM_DMGUP)

    # Some challenge to reach endgame
    grid.hline(205, 121, 3, SPIKE)
    grid.platform(206, 117, 3)
    grid.platform(211, 115, 3)

    grid.set(209, 116, ENEMY_FLYER)
    grid.set(209, 121, SPRING)

    # Endgame!
    grid.set(213, 121, ITEM_CKPT)
    grid.set(213, 114, ITEM_ENDGAME)

    # Final NPC
    grid.set(211, 121, NPC_1)


# ======================================================================
# MAIN
# ======================================================================

def format_tilemap_data(rows):
    """Format tilemap data in Pyxel's exact TOML format."""
    # Pyxel format: data = [[0, 2, 0, 2, ...], [1, 3, ...], ...]
    # Each inner array on its own line, no trailing commas, no extra spaces
    lines = []
    for i, row in enumerate(rows):
        row_str = ", ".join(str(v) for v in row)
        if i < len(rows) - 1:
            lines.append(f"[{row_str}],")
        else:
            lines.append(f"[{row_str}]")
    return "data = [" + " ".join(lines) + "]"


def replace_tilemap_data(toml_str, tilemap_index, new_rows):
    """Replace tilemap data section in TOML string, preserving all other content."""
    import re

    # Find all [[tilemaps]] sections
    tilemap_starts = [m.start() for m in re.finditer(r'^\[\[tilemaps\]\]', toml_str, re.MULTILINE)]

    if tilemap_index >= len(tilemap_starts):
        raise ValueError(f"Tilemap {tilemap_index} not found")

    section_start = tilemap_starts[tilemap_index]

    # Find the data field within this tilemap section
    # Look for "data = [" after the section header
    if tilemap_index + 1 < len(tilemap_starts):
        section_end = tilemap_starts[tilemap_index + 1]
    else:
        # Find next section type (could be [[sounds]], [[musics]], etc.)
        next_section = re.search(r'^\[\[(?!tilemaps)', toml_str[section_start + 1:], re.MULTILINE)
        if next_section:
            section_end = section_start + 1 + next_section.start()
        else:
            section_end = len(toml_str)

    section = toml_str[section_start:section_end]

    # Find "data = [" in section
    data_match = re.search(r'^data = \[', section, re.MULTILINE)
    if not data_match:
        raise ValueError("Could not find 'data = [' in tilemap section")

    data_start = data_match.start()

    # Find matching closing bracket - need to count bracket depth
    bracket_depth = 0
    data_abs_start = section_start + data_start
    i = data_abs_start + len("data = [")
    bracket_depth = 1

    while i < len(toml_str) and bracket_depth > 0:
        if toml_str[i] == '[':
            bracket_depth += 1
        elif toml_str[i] == ']':
            bracket_depth -= 1
        i += 1

    data_abs_end = i  # position after closing ]

    # Build replacement
    new_data_str = format_tilemap_data(new_rows)

    # Replace
    result = toml_str[:data_abs_start] + new_data_str + toml_str[data_abs_end:]
    return result


def main():
    pyxres_path = "mnt/pyxelvania/assets/pyxelvania.pyxres"
    backup_path = pyxres_path + ".backup2"

    if not os.path.exists(backup_path):
        shutil.copy2(pyxres_path, backup_path)
        print(f"Backup: {backup_path}")

    with zipfile.ZipFile(pyxres_path, 'r') as z:
        toml_str = z.read('pyxel_resource.toml').decode()
    data = toml.loads(toml_str)

    grid = TileGrid()
    grid.load_existing(data['tilemaps'][0]['data'])
    before = len(grid.tiles)
    print(f"Existing tiles: {before}")

    # Build all rooms
    builders = [
        ("Connector", build_connector),
        ("A1 Forest Entry", build_a1),
        ("A2 Key Room", build_a2),
        ("A3 Platforming", build_a3),
        ("A4 Pre-Boss", build_a4),
        ("Boss1 Arena", build_boss1),
        ("Turn1 (WallJump reward)", build_turn1),
        ("C1 Ice Intro", build_c1),
        ("C2 Ice Puzzle", build_c2),
        ("C3 Shooters+Key", build_c3),
        ("C4 Pre-Boss2", build_c4),
        ("Boss2 Arena", build_boss2),
        ("Turn2 (Dash reward)", build_turn2),
        ("E1 Dash Tutorial", build_e1),
        ("E2 Spike Dash", build_e2),
        ("E3 Charger Gauntlet", build_e3),
        ("E4 Pre-MidBoss", build_e4),
        ("Mid-Boss (DownAtk)", build_midboss),
        ("Final Room", build_final),
    ]

    for name, fn in builders:
        fn(grid)
        print(f"  Built: {name}")

    # Place ALL doors AFTER all rooms are built (so room walls don't overwrite doors)
    all_doors = [
        # Connector from existing map
        (103, 86),
        # Row A: going right
        (119, 88),   # Connector -> A1
        (135, 88),   # A1 -> A2
        (151, 88),   # A2 -> A3
        (167, 88),   # A3 -> A4
        (183, 90),   # A4 -> Boss1 (LOCKED at 183,88 blocks direct)
        (199, 88),   # Boss1 -> Turn1
        # Turn1 -> Row B
        (199, 103),  # Turn1 -> C1
        # Row B: going left
        (183, 103),  # C1 -> C2
        (167, 103),  # C2 -> C3
        (151, 103),  # C3 -> C4
        (135, 103),  # C4 -> Boss2 (LOCKED at 136,103 blocks direct)
        (119, 103),  # Boss2 -> Turn2
        # Turn2 -> Row C
        (119, 117),  # Turn2 -> E1
        # Row C: going right
        (135, 117),  # E1 -> E2
        (151, 117),  # E2 -> E3
        (167, 117),  # E3 -> E4
        (183, 119),  # E4 -> MidBoss (LOCKED at 183,117 blocks direct)
        (199, 117),  # MidBoss -> Final
    ]
    for dx, dy in all_doors:
        grid.set(dx, dy, DOOR_R)
        grid.set(dx + 1, dy, DOOR_L)

    # LOCKED tiles: placed adjacent to door (inside the room), not ON the door
    # Player must have key to unlock, then can proceed through door
    grid.set(182, 88, LOCKED)   # A4: locked tile next to door on right wall
    grid.set(137, 103, LOCKED)  # C4: locked tile next to door on left wall
    grid.set(182, 117, LOCKED)  # E4: locked tile next to door on right wall

    print("  Placed all door connections and locks")

    after = len(grid.tiles)
    print(f"Total tiles: {after} (+{after - before} new)")

    # Write back - preserve original TOML format, only replace tilemap 0 data
    new_rows = grid.to_rows()

    with zipfile.ZipFile(pyxres_path, 'r') as z:
        toml_str_orig = z.read('pyxel_resource.toml').decode()

    # Find tilemap 0's data section and replace it
    # Original format: [[tilemaps]]\nwidth = 256\nheight = 256\nimgsrc = 0\ndata = [[...], [...], ...]
    toml_str_new = replace_tilemap_data(toml_str_orig, 0, new_rows)

    with zipfile.ZipFile(pyxres_path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('pyxel_resource.toml', toml_str_new)

    # Verify by re-reading
    with zipfile.ZipFile(pyxres_path, 'r') as z:
        vdata = toml.loads(z.read('pyxel_resource.toml').decode())
    saved_rows = vdata['tilemaps'][0]['data']
    print(f"Saved: {len(saved_rows)} rows")

    # Verify data matches
    match = True
    for y in range(len(new_rows)):
        if y < len(saved_rows):
            if new_rows[y] != saved_rows[y]:
                print(f"  Row {y} MISMATCH!")
                match = False
        else:
            print(f"  Row {y} MISSING in saved!")
            match = False
    if match:
        print("Data verification: OK")
    print("Done!")


if __name__ == "__main__":
    main()
