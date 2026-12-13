import math
import random

WIDTH, HEIGHT = 800, 600

ENEMY_TYPES = {
    "normal":  {"radius": 16, "speed": 2.3, "hp": 45,  "damage": 15, "gold": 12, "color": (220, 50, 50)},
    "runner":  {"radius": 11, "speed": 4.2, "hp": 25,  "damage": 10, "gold": 10, "color": (255, 220, 40)},
    "shield":  {"radius": 18, "speed": 1.9, "hp": 70,  "damage": 15, "gold": 22, "color": (60, 140, 255)},
    "tank":    {"radius": 25, "speed": 1.3, "hp": 160, "damage": 25, "gold": 35, "color": (160, 60, 220)},
    "bomber":  {"radius": 15, "speed": 3.0, "hp": 35,  "damage": 20, "gold": 18, "color": (255, 110, 20)},
    "shooter": {"radius": 16, "speed": 1.8, "hp": 55,  "damage": 12, "gold": 25, "color": (40, 210, 160)}
}

class EnemyBullet:
    def __init__(self, x, y, angle, damage):
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * 5.5
        self.vy = math.sin(angle) * 5.5
        self.damage = damage
        self.radius = 6

    def move(self):
        self.x += self.vx
        self.y += self.vy

class Enemy:
    def __init__(self, wave, enemy_type="normal"):
        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":      self.x, self.y = random.randint(0, WIDTH), -25
        elif side == "bottom": self.x, self.y = random.randint(0, WIDTH), HEIGHT + 25
        elif side == "left":   self.x, self.y = -25, random.randint(0, HEIGHT)
        else:                  self.x, self.y = WIDTH + 25, random.randint(0, HEIGHT)

        cfg = ENEMY_TYPES[enemy_type]
        self.type = enemy_type
        self.radius = cfg["radius"]
        self.color = cfg["color"]
        self.damage = cfg["damage"]
        self.gold = cfg["gold"] + wave * 2
        self.speed = cfg["speed"] + min(1.5, wave * 0.1)
        self.max_hp = int(cfg["hp"] * (1 + (wave - 1) * 0.25))
        self.hp = self.max_hp
        self.angle = 0.0
        self.last_shot = 0

    def update(self, player, enemy_bullets, now):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        self.angle = math.atan2(dy, dx)

        # Стрелок останавливается на дистанции 260 пикселей и стреляет
        if self.type == "shooter":
            if dist > 260:
                self.x += math.cos(self.angle) * self.speed
                self.y += math.sin(self.angle) * self.speed
            elif dist < 180:
                # Отходит назад, если игрок подошёл слишком близко
                self.x -= math.cos(self.angle) * (self.speed * 0.7)
                self.y -= math.sin(self.angle) * (self.speed * 0.7)

            if now - self.last_shot >= 1800:
                self.last_shot = now
                bx = self.x + math.cos(self.angle) * (self.radius + 6)
                by = self.y + math.sin(self.angle) * (self.radius + 6)
                enemy_bullets.append(EnemyBullet(bx, by, self.angle, self.damage))
        else:
            self.x += math.cos(self.angle) * self.speed
            self.y += math.sin(self.angle) * self.speed

def spawn_enemy_for_wave(wave):
    pool = ["normal", "normal"]
    if wave >= 2: pool.extend(["runner", "runner", "shield"])
    if wave >= 3: pool.extend(["tank", "shooter"])
    if wave >= 4: pool.append("bomber")
    return Enemy(wave, random.choice(pool))
