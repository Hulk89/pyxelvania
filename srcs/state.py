from typing import Union, TYPE_CHECKING

if TYPE_CHECKING:
    from srcs.player import Player
from srcs.constants import (
    NPC_1,
    NPC_2,
    ITEM_KEY,
    ITEM_CKPT,
    ITEM_HEART,
    ITEM_SLIDE,
    ITEM_DBJMP,
    ITEM_MAGICSTICK,
    ITEM_ENDGAME,
    # 새 아이템
    ITEM_WALLJUMP,
    ITEM_DASH,
    ITEM_DOWNATTACK,
    ITEM_DMGUP,
    ITEM_SHIELD,
    # 기존 적
    ENEMY_1,
    ENEMY_2,
    ENEMY_3,
    ENEMY_4,
    # 새 적
    ENEMY_FLYER,
    ENEMY_SHOOTER,
    ENEMY_CHARGER,
    ENEMY_JUMPER,
    ENEMY_SHIELDER,
    ENEMY_BOSS1,
    ENEMY_BOSS2,
)
from srcs.objects import (
    EndGameObject,
    KeyObject,
    MagicStickObject,
    SlideObject,
    DJumpObject,
    CKPTObject,
    HeartObject,
    NPCObject1,
    NPCObject2,
    # 새 아이템
    WallJumpObject,
    DashObject,
    DownAttackObject,
    DmgUpObject,
    ShieldObject,
)
from srcs.utils import get_tile
from srcs.vector import Vector2D
from srcs.enemies import (
    Enemy1, Enemy2, Enemy3, Enemy4,
    EnemyFlyer, EnemyShooter, EnemyCharger, EnemyJumper, EnemyShielder,
    Boss1, Boss2,
)


class GameState:
    player: Union[None, "Player"] = None
    ## player state
    player_state = {
        "keys": 0,
        "hp": 2,
        "max_jump": 1,
        "damage": 2,
        "slide": False,
        "ckpt_pos": (0, 0),
        "max_bullet": 2,
        # --- NEW abilities ---
        "wall_jump": False,
        "dash": False,
        "down_attack": False,
    }
    map_state = []
    visited_map = set()
    eaten_item_pos = []
    # --- NEW: 파괴된 벽 위치 (맵 리로드시에도 유지) ---
    broken_walls = []


def extract_obj_from_tilemap(b, u, v, w, h):
    """타일맵에서 오브젝트(적, 아이템, NPC)를 추출해서 게임 오브젝트로 생성"""
    remove_obj = [
        NPC_1, NPC_2,
        ITEM_DBJMP, ITEM_SLIDE, ITEM_HEART, ITEM_CKPT,
        ITEM_KEY, ITEM_MAGICSTICK, ITEM_ENDGAME,
        # 새 아이템
        ITEM_WALLJUMP, ITEM_DASH, ITEM_DOWNATTACK, ITEM_DMGUP, ITEM_SHIELD,
        # 기존 적
        ENEMY_1, ENEMY_2, ENEMY_3, ENEMY_4,
        # 새 적
        ENEMY_FLYER, ENEMY_SHOOTER, ENEMY_CHARGER, ENEMY_JUMPER, ENEMY_SHIELDER,
        ENEMY_BOSS1, ENEMY_BOSS2,
    ]

    # 타일 -> 생성 함수 매핑
    tile_to_class = {
        ITEM_KEY: KeyObject,
        ITEM_HEART: HeartObject,
        ITEM_SLIDE: SlideObject,
        ITEM_DBJMP: DJumpObject,
        ITEM_CKPT: CKPTObject,
        ITEM_MAGICSTICK: MagicStickObject,
        ITEM_ENDGAME: EndGameObject,
        # 새 아이템
        ITEM_WALLJUMP: WallJumpObject,
        ITEM_DASH: DashObject,
        ITEM_DOWNATTACK: DownAttackObject,
        ITEM_DMGUP: DmgUpObject,
        ITEM_SHIELD: ShieldObject,
        # 기존 적
        ENEMY_1: Enemy1,
        ENEMY_2: Enemy2,
        ENEMY_3: Enemy3,
        ENEMY_4: Enemy4,
        # 새 적
        ENEMY_FLYER: EnemyFlyer,
        ENEMY_SHOOTER: EnemyShooter,
        ENEMY_CHARGER: EnemyCharger,
        ENEMY_JUMPER: EnemyJumper,
        ENEMY_SHIELDER: EnemyShielder,
        ENEMY_BOSS1: Boss1,
        ENEMY_BOSS2: Boss2,
        # NPC
        NPC_1: NPCObject1,
        NPC_2: NPCObject2,
    }

    removes = []
    for cx in range(u // 8, u // 8 + w // 8):
        for cy in range(v // 8, v // 8 + h // 8):
            tile = get_tile(cx, cy, b)
            if tile in remove_obj:
                removes.append((0, 0, cx, cy))
                pos = Vector2D(cx * 8, cy * 8)
                if pos in GameState.eaten_item_pos:
                    continue
                cls = tile_to_class.get(tile)
                if cls:
                    _ = cls(pos)

    return removes
