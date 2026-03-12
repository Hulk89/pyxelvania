import math
from time import time

import pyxel as px

from .constants import WHITE, RED, ORANGE, YELLOW, PURPLE, CYAN, GREEN
from .base import (
    CircleCollisionInterface,
    Updatable,
    Drawable,
    ASprite,
    Sprite,
    Image,
    Layer,
)
from .vector import Vector2D
from .utils import push_back, colliding_wall
from .particles import ParticlesExplosion

# =============================================================================
# 기존 적 스프라이트 정의
# =============================================================================
ENEMY_1_DICT = {
    "run": {"frames": [(40, 0, 8, 8), (48, 0, 8, 8)], "loop": True},
}

ENEMY_2_DICT = {
    "run": {"frames": [(40, 8, 8, 8), (48, 8, 8, 8)], "loop": True},
}

ENEMY_3_DICT = {
    "run": {"frames": [(56, 0, 8, 8), (64, 0, 8, 8)], "loop": True},
}

ENEMY_4_DICT = {
    "run": {"frames": [(56, 8, 8, 8), (64, 8, 8, 8)], "loop": True},
}

# =============================================================================
# 새 적 스프라이트 정의
# pyxres 에디터에서 해당 위치에 스프라이트를 그려주세요
# =============================================================================
ENEMY_FLYER_DICT = {
    "fly": {"frames": [(72, 0, 8, 8), (80, 0, 8, 8)], "loop": True},
}

ENEMY_SHOOTER_DICT = {
    "idle": {"frames": [(72, 8, 8, 8), (80, 8, 8, 8)], "loop": True},
    "shoot": {"frames": [(88, 8, 8, 8), (96, 8, 8, 8)], "loop": False},
}

ENEMY_CHARGER_DICT = {
    "idle": {"frames": [(72, 16, 8, 8), (80, 16, 8, 8)], "loop": True},
    "charge": {"frames": [(88, 16, 8, 8), (96, 16, 8, 8)], "loop": True},
}

ENEMY_JUMPER_DICT = {
    "run": {"frames": [(72, 24, 8, 8), (80, 24, 8, 8)], "loop": True},
    "jump": {"frames": [(88, 24, 8, 8)], "loop": False},
}

ENEMY_SHIELDER_DICT = {
    "guard": {"frames": [(72, 32, 8, 8), (80, 32, 8, 8)], "loop": True},
}

# 보스 스프라이트 (16x16)
BOSS1_DICT = {
    "idle": {"frames": [(96, 0, 16, 16), (112, 0, 16, 16)], "loop": True},
    "attack": {"frames": [(96, 16, 16, 16), (112, 16, 16, 16)], "loop": False},
    "rage": {"frames": [(96, 32, 16, 16), (112, 32, 16, 16)], "loop": True},
}

BOSS2_DICT = {
    "idle": {"frames": [(128, 0, 16, 16), (144, 0, 16, 16)], "loop": True},
    "attack": {"frames": [(128, 16, 16, 16), (144, 16, 16, 16)], "loop": False},
    "rage": {"frames": [(128, 32, 16, 16), (144, 32, 16, 16)], "loop": True},
}

# 적 투사체
ENEMY_BULLET_IMG = (88, 0, 4, 4)


# =============================================================================
# 기본 Enemy 클래스
# =============================================================================
class Enemy(CircleCollisionInterface, Updatable, Drawable):
    def __init__(self, pos, info_dict, freq, hp, vel=2, atk=1):
        self.max_hp = self.hp = hp
        self.direction_left = True
        self.dx = 0
        self.dy = 0
        self.atk = atk
        self.vel = vel
        self.state = list(info_dict.keys())[0]
        self.asprites = {
            k: ASprite([Image(*uvwh) for uvwh in v["frames"]], freq, loop=v["loop"])
            for k, v in info_dict.items()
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
        if state != self.state and state in self.asprites:
            self.state = state
            self.asprites[state].reset()

    def update(self, dt, t):
        self.dy += 0.5 * dt

        if self.direction_left:
            self.dx = -self.vel * dt
        else:
            self.dx = self.vel * dt
        self.dy = min(4, max(-6, self.dy))
        x, y = push_back(*self.pos, self.dx, self.dy)
        self.pos = Vector2D(x, int(y))

        self.sprite.update(dt, t)

    def draw(self):
        self.img.flip = self.direction_left is False
        self.sprite.draw(self.pos)
        if self.hp != self.max_hp:
            px.rect(*(self.pos + Vector2D(0, -3)), 8, 3, WHITE)
            px.rect(
                *(self.pos + Vector2D(1, -2)),
                max(1, (self.hp * 6) // self.max_hp),
                1,
                RED,
            )

    def remove(self):
        ParticlesExplosion(
            self.pos + Vector2D(4, 4),
            [RED, ORANGE, YELLOW],
            duration=0.3,
            num_particles=15,
            vel_range=(5, 15),
        )
        self.stop_draw()
        self.stop_update()
        del self


# =============================================================================
# 기존 적 (호환성 유지)
# =============================================================================
class Enemy1(Enemy):
    """느린 슬라임"""
    def __init__(self, pos):
        super().__init__(pos, ENEMY_1_DICT, 0.4, 1, 1)


class Enemy2(Enemy):
    """빠른 적"""
    def __init__(self, pos):
        super().__init__(pos, ENEMY_2_DICT, 0.2, 8, 2)


class Enemy3(Enemy):
    """강한 적"""
    def __init__(self, pos):
        super().__init__(pos, ENEMY_3_DICT, 0.4, 5, 3, 2)


class Enemy4(Enemy):
    """엘리트 적"""
    def __init__(self, pos):
        super().__init__(pos, ENEMY_4_DICT, 0.2, 20, 8, 2)


# =============================================================================
# 새 적 타입들
# =============================================================================

class EnemyFlyer(Enemy):
    """
    비행 적 - 사인파 패턴으로 공중을 떠다님.
    중력 무시. 벽에 닿으면 방향 전환.
    """
    def __init__(self, pos):
        self.origin_y = pos.y
        self.fly_time = 0
        self.amplitude = 16
        self.frequency = 2.0
        super().__init__(pos, ENEMY_FLYER_DICT, 0.3, 3, 5, 1)

    def update(self, dt, t):
        self.fly_time += dt

        if self.direction_left:
            self.dx = -self.vel * dt
        else:
            self.dx = self.vel * dt

        new_x = self.pos.x + self.dx
        tile, _ = colliding_wall(new_x, self.pos.y, False, False)
        if tile:
            self.direction_left = not self.direction_left
            new_x = self.pos.x

        new_y = self.origin_y + self.amplitude * math.sin(self.fly_time * self.frequency)
        self.pos = Vector2D(int(new_x), int(new_y))
        self.sprite.update(dt, t)


class EnemyBullet(CircleCollisionInterface, Updatable, Drawable):
    """적이 발사하는 투사체"""
    def __init__(self, pos, direction_left, speed=30):
        self.dx = -speed if direction_left else speed
        self.sprite = Sprite(Image(*ENEMY_BULLET_IMG), PURPLE)
        self.lifetime = 3.0
        self.spawn_time = time()
        self.atk = 1
        super().__init__(pos, 4, 4)
        self.set_draw_layer(Layer.fg)
        self.start_update()

    def update(self, dt, t):
        x, y = self.pos
        x += int(self.dx * dt)
        self.pos = (x, y)

        tile, _ = colliding_wall(x, y, False, False, 4)
        if tile or (t - self.spawn_time) > self.lifetime:
            self.remove()

    def draw(self):
        self.sprite.draw(self.pos)

    def remove(self):
        ParticlesExplosion(
            self.pos,
            [RED, ORANGE],
            vel_range=(5, 10),
            num_particles=8,
            duration=0.2,
        )
        self.stop_draw()
        self.stop_update()


class EnemyShooter(Enemy):
    """
    원거리 적 - 플레이어 감지 시 투사체 발사.
    제자리에서 움직이지 않고 주기적으로 공격.
    """
    def __init__(self, pos):
        self.shoot_cooldown = 2.0
        self.last_shot = 0
        self.detect_range = 60
        super().__init__(pos, ENEMY_SHOOTER_DICT, 0.3, 4, 0, 1)

    def update(self, dt, t):
        from .state import GameState
        player = GameState.player
        if player is None:
            return

        self.direction_left = player.pos.x < self.pos.x

        dist = (player.pos - self.pos).norm()
        if dist < self.detect_range and (t - self.last_shot) > self.shoot_cooldown:
            self.last_shot = t
            self.change_state("shoot")
            bullet_x = self.pos.x + (-4 if self.direction_left else 8)
            EnemyBullet(
                Vector2D(bullet_x, self.pos.y + 2),
                self.direction_left,
            )

        if self.state == "shoot" and self.sprite.is_ended:
            self.change_state("idle")

        # 중력만 (이동 없음)
        self.dy += 0.5 * dt
        self.dy = min(4, self.dy)
        x, y = push_back(*self.pos, 0, self.dy)
        self.pos = Vector2D(x, int(y))
        self.sprite.update(dt, t)


class EnemyCharger(Enemy):
    """
    돌진 적 - 순찰하다가 플레이어 감지 시 빠르게 돌진.
    돌진 후 잠시 쿨다운.
    """
    def __init__(self, pos):
        self.detect_range = 48
        self.charge_speed = 40
        self.normal_speed = 3
        self.is_charging = False
        self.charge_duration = 0.8
        self.charge_cooldown = 1.5
        self.charge_start = 0
        self.last_charge_end = 0
        super().__init__(pos, ENEMY_CHARGER_DICT, 0.2, 6, 3, 2)

    def update(self, dt, t):
        from .state import GameState
        player = GameState.player
        if player is None:
            return

        self.dy += 0.5 * dt
        dist = (player.pos - self.pos).norm()

        if self.is_charging:
            if (t - self.charge_start) > self.charge_duration:
                self.is_charging = False
                self.last_charge_end = t
                self.change_state("idle")
            else:
                speed = self.charge_speed * dt
                self.dx = -speed if self.direction_left else speed
        else:
            if dist < self.detect_range and (t - self.last_charge_end) > self.charge_cooldown:
                self.is_charging = True
                self.charge_start = t
                self.direction_left = player.pos.x < self.pos.x
                self.change_state("charge")
            else:
                speed = self.normal_speed * dt
                self.dx = -speed if self.direction_left else speed

        self.dy = min(4, max(-6, self.dy))
        old_x = self.pos.x
        x, y = push_back(*self.pos, self.dx, self.dy)
        self.pos = Vector2D(x, int(y))

        # 순찰 중 벽 충돌 시 방향 전환
        if not self.is_charging and abs(x - old_x) < 0.1 and abs(self.dx) > 0.1:
            self.direction_left = not self.direction_left

        self.sprite.update(dt, t)


class EnemyJumper(Enemy):
    """
    점프 적 - 바닥에서 주기적으로 높이 점프.
    착지 시 주변에 작은 충격파 파티클.
    """
    def __init__(self, pos):
        self.jump_interval = 1.5
        self.last_jump = 0
        self.was_airborne = False
        super().__init__(pos, ENEMY_JUMPER_DICT, 0.3, 5, 4, 1)

    def update(self, dt, t):
        self.dy += 0.5

        on_ground = colliding_wall(self.pos.x, self.pos.y + 1, True)[0] is not None
        if on_ground and (t - self.last_jump) > self.jump_interval:
            self.dy = -5
            self.last_jump = t
            self.change_state("jump")
            self.was_airborne = True

        if self.was_airborne and on_ground and self.dy >= 0:
            self.was_airborne = False
            self.change_state("run")
            ParticlesExplosion(
                self.pos + Vector2D(4, 8),
                [WHITE, CYAN],
                duration=0.2,
                num_particles=6,
                vel_range=(3, 8),
                acceleration=-0.5,
            )

        if self.direction_left:
            self.dx = -self.vel * dt
        else:
            self.dx = self.vel * dt

        self.dy = min(4, max(-6, self.dy))
        old_x = self.pos.x
        x, y = push_back(*self.pos, self.dx, self.dy)
        self.pos = Vector2D(x, int(y))

        if abs(x - old_x) < 0.1 and abs(self.dx) > 0.1:
            self.direction_left = not self.direction_left

        self.sprite.update(dt, t)


class EnemyShielder(Enemy):
    """
    방패 적 - 정면 공격 무효화.
    뒤에서 공격하거나 내려찍기로만 데미지 가능.
    """
    def __init__(self, pos):
        self.shield_active = True
        super().__init__(pos, ENEMY_SHIELDER_DICT, 0.4, 6, 2, 1)

    def is_shielded_from(self, attacker_pos):
        """공격자 위치에서 방패가 막고 있는지"""
        if not self.shield_active:
            return False
        if self.direction_left and attacker_pos.x < self.pos.x:
            return True
        if not self.direction_left and attacker_pos.x > self.pos.x:
            return True
        return False

    def update(self, dt, t):
        self.dy += 0.5 * dt
        if self.direction_left:
            self.dx = -self.vel * dt
        else:
            self.dx = self.vel * dt

        self.dy = min(4, max(-6, self.dy))
        old_x = self.pos.x
        x, y = push_back(*self.pos, self.dx, self.dy)
        self.pos = Vector2D(x, int(y))

        if abs(x - old_x) < 0.1 and abs(self.dx) > 0.1:
            self.direction_left = not self.direction_left

        self.sprite.update(dt, t)

    def draw(self):
        self.img.flip = self.direction_left is False
        self.sprite.draw(self.pos)
        # 방패 표시
        if self.shield_active:
            if self.direction_left:
                px.rect(self.pos.x - 1, self.pos.y + 1, 1, 6, CYAN)
            else:
                px.rect(self.pos.x + 8, self.pos.y + 1, 1, 6, CYAN)
        if self.hp != self.max_hp:
            px.rect(*(self.pos + Vector2D(0, -3)), 8, 3, WHITE)
            px.rect(
                *(self.pos + Vector2D(1, -2)),
                max(1, (self.hp * 6) // self.max_hp),
                1,
                RED,
            )


# =============================================================================
# 보스
# =============================================================================

class Boss(CircleCollisionInterface, Updatable, Drawable):
    """
    보스 기본 클래스 - 16x16 크기.
    HP 50% 이하시 rage 모드.
    """
    def __init__(self, pos, info_dict, freq, hp, atk=2):
        self.max_hp = self.hp = hp
        self.direction_left = True
        self.dx = 0
        self.dy = 0
        self.atk = atk
        self.vel = 5
        self.is_boss = True
        self.is_rage = False
        self.state = "idle"
        self.attack_cooldown = 2.0
        self.last_attack = 0
        self.asprites = {
            k: ASprite([Image(*uvwh) for uvwh in v["frames"]], freq, loop=v["loop"])
            for k, v in info_dict.items()
        }
        super().__init__(pos, 16, 16)
        self.start_update()
        self.set_draw_layer(Layer.obj)

    @property
    def sprite(self):
        return self.asprites[self.state]

    @property
    def img(self):
        return self.sprite.img

    def change_state(self, state):
        if state != self.state and state in self.asprites:
            self.state = state
            self.asprites[state].reset()

    def update(self, dt, t):
        from .state import GameState
        player = GameState.player
        if player is None:
            return

        self.direction_left = player.pos.x < self.pos.x

        # rage 모드 전환
        if not self.is_rage and self.hp <= self.max_hp // 2:
            self.is_rage = True
            self.vel *= 1.5
            self.attack_cooldown *= 0.6
            self.change_state("rage")
            ParticlesExplosion(
                self.pos + Vector2D(8, 8),
                [RED, ORANGE, YELLOW],
                duration=0.5,
                num_particles=30,
                vel_range=(10, 25),
            )

        self.boss_ai(dt, t, player)

        self.dy += 0.5
        self.dy = min(4, max(-6, self.dy))
        x, y = push_back(*self.pos, self.dx, self.dy)
        self.pos = Vector2D(x, int(y))
        self.sprite.update(dt, t)

    def boss_ai(self, dt, t, player):
        pass

    def draw(self):
        self.img.flip = self.direction_left is False
        self.sprite.draw(self.pos)
        # 보스 HP 바 (크게)
        bar_w = 16
        px.rect(*(self.pos + Vector2D(0, -4)), bar_w, 3, WHITE)
        hp_w = max(1, (self.hp * (bar_w - 2)) // self.max_hp)
        color = RED if self.is_rage else GREEN
        px.rect(*(self.pos + Vector2D(1, -3)), hp_w, 1, color)

    def remove(self):
        for _ in range(3):
            ParticlesExplosion(
                self.pos + Vector2D(8, 8),
                [RED, ORANGE, YELLOW, WHITE],
                duration=0.6,
                num_particles=40,
                vel_range=(10, 30),
            )
        self.stop_draw()
        self.stop_update()
        del self


class Boss1(Boss):
    """
    동굴 보스 - 플레이어에게 돌진 + 점프 공격.
    rage: 속도/빈도 증가.
    """
    def __init__(self, pos):
        self.is_jumping = False
        super().__init__(pos, BOSS1_DICT, 0.3, 40, 2)

    def boss_ai(self, dt, t, player):
        dist = (player.pos - self.pos).norm()

        speed = self.vel * dt
        if self.is_rage:
            speed *= 1.3
        self.dx = -speed if self.direction_left else speed

        on_ground = colliding_wall(self.pos.x, self.pos.y + 1, True)[0] is not None
        if on_ground and dist < 40 and (t - self.last_attack) > self.attack_cooldown:
            self.last_attack = t
            self.dy = -6
            self.is_jumping = True
            if not self.is_rage:
                self.change_state("attack")

        if self.is_jumping and on_ground and self.dy >= 0:
            self.is_jumping = False
            ParticlesExplosion(
                self.pos + Vector2D(8, 16),
                [WHITE, ORANGE],
                duration=0.3,
                num_particles=12,
                vel_range=(5, 15),
            )
            if self.is_rage:
                self.change_state("rage")
            else:
                self.change_state("idle")


class Boss2(Boss):
    """
    성 보스 - 투사체 발사 + 소환.
    rage: 투사체 수 증가.
    """
    def __init__(self, pos):
        self.summon_cooldown = 8.0
        self.last_summon = 0
        super().__init__(pos, BOSS2_DICT, 0.3, 50, 1)
        self.attack_cooldown = 1.5

    def boss_ai(self, dt, t, player):
        self.dx = 0

        if (t - self.last_attack) > self.attack_cooldown:
            self.last_attack = t
            self.change_state("attack")
            for d in [True, False]:
                EnemyBullet(
                    Vector2D(self.pos.x + 8, self.pos.y + 8),
                    d, speed=20,
                )
                if self.is_rage:
                    EnemyBullet(
                        Vector2D(self.pos.x + 8, self.pos.y + 4),
                        d, speed=25,
                    )

        if self.state == "attack" and self.sprite.is_ended:
            self.change_state("rage" if self.is_rage else "idle")

        self.dy += 0.5
