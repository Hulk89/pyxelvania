import pyxel as px

from .constants import (
    FLOOR_TILE,
    WALL_TILE,
    SLIDE_TILE,
    LOCKED_TILE,
    SPIKE_TILE,
    SPRING_TILE,
    BREAKABLE_TILE,
    ICE_TILE,
    LAVA_TILE,
    BLANK_TILE,
)


def get_tile(tile_x, tile_y, bank=0):
    return px.tilemaps[bank].pget(tile_x, tile_y)


def colliding_wall(x, y, is_falling, is_sliding=False, size=8):
    """벽 충돌 체크. 부서지는 벽도 일반 벽처럼 취급."""
    x1 = px.floor(x) // 8
    y1 = px.floor(y) // 8
    x2 = (px.ceil(x) + size - 1) // 8
    y2 = (px.ceil(y) + size - 1) // 8
    for yi in range(y1, y2 + 1):
        for xi in range(x1, x2 + 1):
            tile = get_tile(xi, yi)
            if tile in [WALL_TILE, LOCKED_TILE, BREAKABLE_TILE] or (
                tile == SLIDE_TILE and not is_sliding
            ):
                return tile, (xi, yi)
    if is_falling and y % 8 == 1:
        for xi in range(x1, x2 + 1):
            if get_tile(xi, y1 + 1) == FLOOR_TILE:
                return FLOOR_TILE, (xi, y1 + 1)
    return None, None


def push_back(x, y, dx, dy, is_sliding=False):
    for _ in range(px.ceil(abs(dy))):
        step = max(-1, min(1, dy))
        c_tile, tile_pos = colliding_wall(x, y + step, dy > 0, is_sliding)
        if c_tile:
            break
        y += step
        dy -= step
    for _ in range(px.ceil(abs(dx))):
        step = max(-1, min(1, dx))
        c_tile, tile_pos = colliding_wall(x + step, y, dy > 0, is_sliding)
        if c_tile:
            break
        x += step
        dx -= step
    return x, y


def is_wall(x, y):
    tile = get_tile(x // 8, y // 8)
    return tile == FLOOR_TILE or tile == WALL_TILE


# =============================================================================
# 새 타일 메카닉 함수들
# =============================================================================

def check_spike(x, y, size=8):
    """가시 타일 위에 있는지 체크"""
    x1 = px.floor(x) // 8
    y1 = px.floor(y) // 8
    x2 = (px.ceil(x) + size - 1) // 8
    y2 = (px.ceil(y) + size - 1) // 8
    for yi in range(y1, y2 + 1):
        for xi in range(x1, x2 + 1):
            if get_tile(xi, yi) == SPIKE_TILE:
                return True
    return False


def check_spring(x, y, size=8):
    """스프링 타일 위에 있는지 체크 (발 아래)"""
    x1 = px.floor(x) // 8
    x2 = (px.ceil(x) + size - 1) // 8
    foot_y = (px.ceil(y) + size) // 8
    for xi in range(x1, x2 + 1):
        if get_tile(xi, foot_y) == SPRING_TILE:
            return True
    return False


def check_ice(x, y, size=8):
    """빙판 타일 위에 있는지 체크 (발 아래)"""
    x1 = px.floor(x) // 8
    x2 = (px.ceil(x) + size - 1) // 8
    foot_y = (px.ceil(y) + size) // 8
    for xi in range(x1, x2 + 1):
        if get_tile(xi, foot_y) == ICE_TILE:
            return True
    return False


def check_lava(x, y, size=8):
    """용암 타일에 닿았는지 체크"""
    x1 = px.floor(x) // 8
    y1 = px.floor(y) // 8
    x2 = (px.ceil(x) + size - 1) // 8
    y2 = (px.ceil(y) + size - 1) // 8
    for yi in range(y1, y2 + 1):
        for xi in range(x1, x2 + 1):
            if get_tile(xi, yi) == LAVA_TILE:
                return True
    return False


def try_break_wall(x, y, direction_right):
    """
    부서지는 벽을 파괴 시도.
    공격 방향의 타일이 BREAKABLE이면 BLANK로 교체.
    Returns: 파괴된 타일 위치 리스트
    """
    if direction_right:
        check_x = (x + 9) // 8
    else:
        check_x = (x - 1) // 8
    check_y1 = y // 8
    check_y2 = (y + 7) // 8

    broken = []
    for cy in range(check_y1, check_y2 + 1):
        if get_tile(check_x, cy) == BREAKABLE_TILE:
            px.tilemaps[0].pset(check_x, cy, BLANK_TILE)
            broken.append((check_x, cy))
    return broken
