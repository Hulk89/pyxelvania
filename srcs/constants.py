# Pyxel config
WIDTH = 128
HEIGHT = 128
MID_W = WIDTH / 2
MID_H = HEIGHT / 2

# tiles
BLANK_TILE = (0, 0)
FLOOR_TILE = (1, 3)
WALL_TILE = (0, 2)
SLIDE_TILE = (1, 2)
LOCKED_TILE = (3, 3)
DOOR_TILE_R = (4, 3)
DOOR_TILE_L = (5, 3)

# --- NEW MAP MECHANIC TILES ---
# pyxres 에디터의 타일맵에서 이 타일 ID를 배치하면 게임 내에서 해당 메카닉이 동작
# 타일 좌표 = 이미지뱅크의 (x*8, y*8) 픽셀 위치
LAVA_TILE = (0, 7)         # 용암 (큰 데미지) -> 이미지 (0, 56)
SPIKE_TILE = (1, 7)        # 가시 (밟으면 데미지) -> 이미지 (8, 56)
SPRING_TILE = (2, 7)       # 스프링 (밟으면 높이 점프) -> 이미지 (16, 56)
BREAKABLE_TILE = (3, 7)    # 부서지는 벽 (공격으로 파괴) -> 이미지 (24, 56)
ICE_TILE = (4, 7)          # 빙판 (미끄러짐) -> 이미지 (32, 56)

# items
ITEM_KEY = (2, 2)
ITEM_HEART = (2, 5)
ITEM_CKPT = (2, 4)
ITEM_SLIDE = (0, 5)
ITEM_DBJMP = (1, 5)
ITEM_MAGICSTICK = (4, 4)
ITEM_ENDGAME = (0, 6)

# --- NEW ITEMS ---
ITEM_WALLJUMP = (1, 6)     # 벽타기 능력
ITEM_DASH = (2, 6)         # 대시 능력
ITEM_DOWNATTACK = (7, 5)   # 내려찍기 능력 - 원래 (3,6)이었으나 기존 맵 타일과 충돌하여 변경
ITEM_DMGUP = (7, 6)        # 공격력 업 - 원래 (4,6)이었으나 기존 맵 타일과 충돌하여 변경
ITEM_SHIELD = (5, 6)       # 보호막 (1회 피격 무시)

# NPC
NPC_1 = (6, 2)
NPC_2 = (6, 3)

# ENEMY
ENEMY_1 = (5, 0)
ENEMY_2 = (5, 1)
ENEMY_3 = (7, 0)
ENEMY_4 = (7, 1)

# --- NEW ENEMIES ---
ENEMY_FLYER = (6, 0)       # 비행 적 (사인파 이동) - 원래 (0,3)이었으나 기존 맵 타일과 충돌하여 변경
ENEMY_SHOOTER = (6, 1)     # 원거리 적 (투사체 발사) - 원래 (1,4)이었으나 기존 맵 타일과 충돌하여 변경
ENEMY_CHARGER = (2, 3)     # 돌진 적 (플레이어 감지시 돌진)
ENEMY_JUMPER = (3, 4)      # 점프 적 (주기적으로 점프)
ENEMY_SHIELDER = (4, 2)    # 방패 적 (정면 공격 무효)
ENEMY_BOSS1 = (5, 4)       # 보스 1
ENEMY_BOSS2 = (5, 5)       # 보스 2


# colors
BLACK = 0
BLUE = 1
PURPLE = 2
DARK_GREEN = 3
BROWN = 4
GREY = 5
LIGHT_GREY = 6
WHITE = 7
RED = 8
ORANGE = 9
YELLOW = 10
GREEN = 11
CYAN = 12
LIGHT_PURPLE = 13
PINK = 14
FLESH = 15

# Sound channels
CHAN_FIRE = 2
CHAN_EFFECT = 3
