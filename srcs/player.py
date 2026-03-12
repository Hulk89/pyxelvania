from time import time
import pyxel as px

from srcs.state import GameState
from srcs.constants import RED, GREEN, CYAN, WHITE, YELLOW
from srcs.base import (
    Updatable,
    Drawable,
    CircleCollisionInterface,
    ASprite,
    Image,
    Layer,
)
from srcs.vector import Vector2D
from srcs.utils import push_back, colliding_wall, is_wall
from srcs.fireball import FireBall
from srcs.particles import ParticlesExplosion

PLAYER = {
    "idle": {"frames": [(8, 0, 8, 8), (24, 0, 8, 8)], "loop": True},
    "run": {"frames": [(8, 0, 8, 8), (16, 0, 8, 8)], "loop": True},
    "attack": {"frames": [(8, 8, 8, 8), (16, 8, 8, 8)], "loop": False},
    "jump-up": {"frames": [(24, 0, 8, 8), (24, 8, 8, 8)], "loop": True},
    "jump-down": {"frames": [(24, 0, 8, 8)], "loop": False},
    "slide": {"frames": [(24, 0, 8, 8), (32, 0, 8, 8)], "loop": False},
    # --- NEW STATES ---
    "wall-slide": {"frames": [(24, 8, 8, 8)], "loop": False},
    "dash": {"frames": [(32, 0, 8, 8), (8, 0, 8, 8)], "loop": False},
    "down-attack": {"frames": [(16, 8, 8, 8)], "loop": False},
}
FREQ = 0.2


def on_pressed_left():
    return px.btn(px.GAMEPAD1_BUTTON_DPAD_LEFT) or px.btn(px.KEY_LEFT)


def on_pressed_right():
    return px.btn(px.GAMEPAD1_BUTTON_DPAD_RIGHT) or px.btn(px.KEY_RIGHT)


def on_pressed_slide():
    return px.btnp(px.GAMEPAD1_BUTTON_B) or px.btnp(px.KEY_Z)


def on_pressed_jump():
    return px.btnp(px.GAMEPAD1_BUTTON_A) or px.btnp(px.KEY_SPACE)


def on_pressed_attack():
    return px.btnp(px.GAMEPAD1_BUTTON_X) or px.btnp(px.KEY_X)


def on_pressed_dash():
    return px.btnp(px.GAMEPAD1_BUTTON_Y) or px.btnp(px.KEY_C)


def on_pressed_down():
    return px.btn(px.GAMEPAD1_BUTTON_DPAD_DOWN) or px.btn(px.KEY_DOWN)


class Player(CircleCollisionInterface, Updatable, Drawable):
    def __init__(self, pos, hp):
        self.jump_cnt = 0
        self.direction_right = True
        self.dx = 0
        self.dy = 0
        self.vel = 40
        self.hp = hp
        self.state = "idle"
        self.is_damaged = False
        self.damaged_time = time()
        # --- NEW: 벽타기 ---
        self.on_wall = False
        self.wall_slide_side = 0  # -1: 왼쪽 벽, 1: 오른쪽 벽
        # --- NEW: 대시 ---
        self.is_dashing = False
        self.dash_start = 0
        self.dash_duration = 0.15      # 대시 지속 시간
        self.dash_cooldown = 0.5
        self.last_dash_end = 0
        self.dash_speed = 120
        # --- NEW: 내려찍기 ---
        self.is_down_attacking = False
        self.down_attack_speed = 80
        # --- NEW: 보호막 ---
        self.shield_count = 0

        self.asprites = {
            k: ASprite([Image(*uvwh) for uvwh in v["frames"]], FREQ, loop=v["loop"])
            for k, v in PLAYER.items()
        }
        super().__init__(pos, 8, 8)
        self.start_update()
        self.set_draw_layer(Layer.obj)

    @property
    def sprite(self):
        return self.asprites[self.state]

    @property
    def img(self):
        return self.sprite.img

    def change_state(self, state):
        if state != self.state:
            self.state = state
            self.asprites[state].reset()

    def add_hp(self, hp):
        self.hp = min(self.hp + hp, GameState.player_state["hp"])

    def damaged(self, direction_left, dmg):
        if self.is_dashing:
            return  # 대시 중 무적

        if not self.is_damaged:
            # 보호막 체크
            if self.shield_count > 0:
                self.shield_count -= 1
                self.is_damaged = True
                self.damaged_time = time()
                ParticlesExplosion(
                    self.pos + Vector2D(4, 4),
                    [CYAN, WHITE],
                    duration=0.3,
                    num_particles=15,
                    vel_range=(5, 15),
                )
                return

            self.damaged_time = time()
            self.is_damaged = True
            self.hp = max(0, self.hp - dmg)
            dpos = Vector2D(-8 if direction_left else 8, -4)
            self.dy = 0
            x, y = push_back(*self.pos, *dpos)
            self.pos = Vector2D(x, int(y))

            ParticlesExplosion(
                self.pos + Vector2D(4, 4),
                [RED, RED, GREEN],
                duration=0.2,
                num_particles=10,
                vel_range=(5, 10),
            )

    def _check_wall_touch(self):
        """벽에 닿아있는지 확인 (벽타기용)"""
        # 왼쪽 벽 체크
        left_tile, _ = colliding_wall(self.pos.x - 1, self.pos.y, False)
        if left_tile:
            return -1
        # 오른쪽 벽 체크
        right_tile, _ = colliding_wall(self.pos.x + 8, self.pos.y, False)
        if right_tile:
            return 1
        return 0

    def update(self, dt, t):
        on_ground = colliding_wall(self.pos.x, self.pos.y + 1, self.dy > 0)[0] is not None

        # === 대시 처리 ===
        if self.is_dashing:
            if (t - self.dash_start) > self.dash_duration:
                self.is_dashing = False
                self.last_dash_end = t
                self.change_state("idle")
            else:
                # 대시 중에는 중력 무시, 수평 이동만
                self.dx = self.dash_speed * dt if self.direction_right else -self.dash_speed * dt
                self.dy = 0
                x, y = push_back(*self.pos, self.dx, 0)
                self.pos = Vector2D(x, int(y))
                self.sprite.update(dt, t)
                return

        # === 내려찍기 처리 ===
        if self.is_down_attacking:
            self.dy = self.down_attack_speed * dt
            self.dx = 0
            x, y = push_back(*self.pos, 0, self.dy)
            self.pos = Vector2D(x, int(y))
            if on_ground:
                self.is_down_attacking = False
                self.change_state("idle")
                self.jump_cnt = 0
                # 착지 충격파
                ParticlesExplosion(
                    self.pos + Vector2D(4, 8),
                    [YELLOW, WHITE],
                    duration=0.3,
                    num_particles=10,
                    vel_range=(5, 15),
                )
            self.sprite.update(dt, t)
            return

        # === 중력 ===
        self.dy += 0.5

        # === 벽타기 체크 ===
        wall_side = self._check_wall_touch()
        can_wall_jump = GameState.player_state.get("wall_jump", False)

        if can_wall_jump and wall_side != 0 and not on_ground and self.dy > 0:
            # 벽에 닿아있고, 떨어지는 중이면 벽 슬라이드
            self.on_wall = True
            self.wall_slide_side = wall_side
            self.dy = min(self.dy, 0.5)  # 느리게 미끄러짐
            self.change_state("wall-slide")
        else:
            self.on_wall = False

        # === 이동 입력 ===
        if on_pressed_left():
            self.direction_right = False
            self.dx = -self.vel * dt
        elif on_pressed_right():
            self.direction_right = True
            self.dx = self.vel * dt
        else:
            self.dx = 0

        if self.state == "slide":
            self.dx *= 1.3

        # === 상태 전환 ===

        # 대시
        if on_pressed_dash() and GameState.player_state.get("dash", False):
            if (t - self.last_dash_end) > self.dash_cooldown:
                self.is_dashing = True
                self.dash_start = t
                self.change_state("dash")
                ParticlesExplosion(
                    self.pos + Vector2D(4, 4),
                    [CYAN, WHITE],
                    duration=0.1,
                    num_particles=5,
                    vel_range=(3, 8),
                )
                return

        # 내려찍기 (공중에서 아래 + 공격)
        if (on_pressed_attack() and on_pressed_down()
                and not on_ground
                and GameState.player_state.get("down_attack", False)):
            self.is_down_attacking = True
            self.change_state("down-attack")
            return

        # 점프 (벽 점프 포함)
        if on_pressed_jump():
            if self.on_wall and can_wall_jump:
                # 벽 점프: 벽 반대 방향으로 튕겨나감
                self.dy = -4.5
                self.direction_right = self.wall_slide_side < 0  # 벽 반대 방향
                kick_dx = 3 if self.direction_right else -3
                x, y = push_back(*self.pos, kick_dx, 0)
                self.pos = Vector2D(x, int(y))
                self.on_wall = False
                self.jump_cnt = 1
                self.change_state("jump-up")
            elif self.jump_cnt < GameState.player_state["max_jump"]:
                self.jump_cnt += 1
                self.change_state("jump-up")
                self.dy = -4
        elif on_pressed_slide() and GameState.player_state["slide"]:
            self.change_state("slide")
        elif on_pressed_attack():
            self.change_state("attack")
            fb_len = len([f for f in Layer.fg if isinstance(f, FireBall)])
            if fb_len < GameState.player_state["max_bullet"]:
                if self.direction_right:
                    fb_pos = self.pos + Vector2D(8, 3)
                else:
                    fb_pos = self.pos + Vector2D(0, 3)
                _ = FireBall(fb_pos, self.direction_right)
        elif self.state not in ["jump-up", "jump-down", "attack", "slide", "wall-slide"]:
            if on_pressed_left() or on_pressed_right():
                self.change_state("run")
            else:
                self.change_state("idle")

        # === 위치 업데이트 ===
        self.dy = min(4, max(-6, self.dy))
        x, y = push_back(*self.pos, self.dx, self.dy, self.state == "slide")
        self.pos = Vector2D(x, int(y))

        # === 상태 전이 ===
        if self.state == "jump-up" and self.dy > 0:
            self.change_state("jump-down")
        elif self.state == "jump-down" and on_ground:
            self.change_state("idle")
        elif self.state == "attack" and self.sprite.is_ended:
            self.change_state("idle")
        elif self.state == "slide" and (t - self.sprite.start_t) > 0.5:
            self.change_state("idle")

        if on_ground:
            self.jump_cnt = 0

        if (t - self.damaged_time) > 1:
            self.is_damaged = False

        self.sprite.update(dt, t)

    def draw(self):
        self.img.flip = not self.direction_right
        if self.is_damaged:
            px.dither(0.5)
        self.sprite.draw(self.pos)
        px.dither(1)

        # 보호막 이펙트
        if self.shield_count > 0:
            px.circb(self.pos.x + 4, self.pos.y + 4, 6, CYAN)

        # 대시 잔상
        if self.is_dashing:
            px.dither(0.3)
            trail_x = self.pos.x + (-6 if self.direction_right else 6)
            self.sprite.draw(Vector2D(trail_x, self.pos.y))
            px.dither(1)
