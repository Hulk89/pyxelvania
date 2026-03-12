import pyxel as px

from srcs.constants import RED, WHITE, WIDTH, HEIGHT, YELLOW, ORANGE, CYAN, GREEN
from srcs.state import GameState
from srcs.base import Image, Layer, Drawable, Sprite
from srcs.vector import Vector2D
from srcs.map_util import is_in


class PlayerItemsHUD(Drawable):
    def __init__(self):
        self.pos = Vector2D(-WIDTH // 2, HEIGHT // 4)

        self.sprites = {
            "key": Sprite(Image(16, 16, 8, 8)),
            "damaged-hp": Sprite(Image(32, 40, 8, 8)),
            "hp": Sprite(Image(16, 40, 8, 8)),
            "slide": Sprite(Image(0, 40, 8, 8)),
            "jump": Sprite(Image(8, 40, 8, 8)),
        }
        self.set_draw_layer(Layer.hud)

    def draw(self):
        state = GameState.player_state
        p_pos = GameState.player.pos
        remain_hp = GameState.player.hp
        p_jump = state["max_jump"] - GameState.player.jump_cnt
        offset = Vector2D(3, 3) + p_pos
        px.rectb(*(self.pos + p_pos), WIDTH // 4 + 10, HEIGHT // 2, ORANGE)
        px.rectb(
            *(self.pos + p_pos + Vector2D(1, 1)),
            WIDTH // 4 - 2 + 10,
            HEIGHT // 2 - 2,
            YELLOW,
        )

        # HP
        for i in range(state["hp"]):
            pos = self.pos + Vector2D(i * 8, 0) + offset
            self.sprites["damaged-hp"].draw(pos)
        for i in range(remain_hp):
            pos = self.pos + Vector2D(i * 8, 0) + offset
            self.sprites["hp"].draw(pos)

        # 점프 횟수
        for i in range(p_jump):
            pos = self.pos + Vector2D(i * 8, 8) + offset
            self.sprites["jump"].draw(pos)

        # 슬라이드
        if state["slide"]:
            pos = self.pos + Vector2D(0, 16) + offset
            self.sprites["slide"].draw(pos)

        # 키
        for i in range(state["keys"]):
            pos = self.pos + Vector2D(i * 8, 24) + offset
            self.sprites["key"].draw(pos)

        # 능력치 텍스트
        info_y = 32
        dmg_pos = self.pos + Vector2D(0, info_y) + offset
        px.text(*dmg_pos, f"atk : {state['damage']}", WHITE)

        # --- 새 능력 아이콘 표시 ---
        ability_y = info_y + 8
        ability_x = 0
        if state.get("wall_jump", False):
            px.text(*(self.pos + Vector2D(ability_x, ability_y) + offset), "WJ", CYAN)
            ability_x += 14
        if state.get("dash", False):
            px.text(*(self.pos + Vector2D(ability_x, ability_y) + offset), "DA", CYAN)
            ability_x += 14
        if state.get("down_attack", False):
            px.text(*(self.pos + Vector2D(ability_x, ability_y) + offset), "DN", CYAN)

        # 보호막
        shield = GameState.player.shield_count
        if shield > 0:
            shield_pos = self.pos + Vector2D(0, ability_y + 8) + offset
            px.text(*shield_pos, f"SH x{shield}", CYAN)


class MiniMapHUD(Drawable):
    def __init__(self):
        self.pos = Vector2D(-WIDTH // 4 + 10, HEIGHT // 4)
        self.set_draw_layer(Layer.hud)

    def draw(self):
        maps = GameState.map_state
        p_pos = GameState.player.pos
        offset = p_pos + Vector2D(3, 3)
        pos = self.pos + offset
        px.rectb(*(self.pos + p_pos), WIDTH // 4 * 3 - 10, HEIGHT // 2, ORANGE)
        px.rectb(
            *(self.pos + p_pos + Vector2D(1, 1)),
            WIDTH // 4 * 3 - 2 - 10,
            HEIGHT // 2 - 2,
            YELLOW,
        )

        for idx, map in enumerate(maps):
            if idx in GameState.visited_map:
                mx, my, mw, mh = tuple(p // 2 for p in map["xywh"])
                xywh = tuple(p * 8 for p in map["xywh"])
                if is_in(*p_pos, *xywh):
                    px.rect(*(pos + Vector2D(mx, my)), mw, mh, ORANGE)
                px.rectb(*(pos + Vector2D(mx, my)), mw, mh, WHITE)

                # 문 표시
                for linked_idx in map["link_to"]:
                    linked_xywh = tuple(p * 8 for p in maps[linked_idx]["xywh"])
                    if xywh[0] > linked_xywh[0]:
                        px.rect(*(pos + Vector2D(mx, my)), 1, mh, RED)
                    else:
                        px.rect(*(pos + Vector2D(mx + mw - 1, my)), 1, mh, RED)


class BossHPHUD(Drawable):
    """
    보스가 현재 방에 있을 때 화면 상단에 보스 HP 바를 표시.
    """
    def __init__(self):
        self.set_draw_layer(Layer.hud)

    def draw(self):
        from srcs.enemies import Boss

        # 현재 방에 보스가 있는지 확인
        bosses = [o for o in Layer.obj if isinstance(o, Boss)]
        if not bosses:
            return

        boss = bosses[0]
        p_pos = GameState.player.pos
        cam_pos = p_pos - Vector2D(WIDTH // 2, HEIGHT // 4)

        # 화면 상단 중앙에 보스 HP 바
        bar_x = cam_pos.x + WIDTH // 4
        bar_y = cam_pos.y + HEIGHT // 2 + 4
        bar_w = WIDTH // 2
        bar_h = 4

        # 배경
        px.rect(bar_x, bar_y, bar_w, bar_h, WHITE)
        # HP
        hp_w = max(1, (boss.hp * (bar_w - 2)) // boss.max_hp)
        color = RED if boss.is_rage else GREEN
        px.rect(bar_x + 1, bar_y + 1, hp_w, bar_h - 2, color)
        # 이름
        px.text(bar_x, bar_y - 6, "BOSS", YELLOW)
