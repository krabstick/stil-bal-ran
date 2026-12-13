import math
import random

WEAPONS = {
    1: {"name": "Пистолет",  "price": 0,   "cooldown": 260, "speed": 13, "damage": 40,  "spread": 0.03, "pellets": 1, "radius": 4, "pierce": 1, "blast": 0,  "shake": 2, "color": (255, 220, 50)},
    2: {"name": "Дробовик",  "price": 120, "cooldown": 750, "speed": 11, "damage": 24,  "spread": 0.26, "pellets": 6, "radius": 4, "pierce": 1, "blast": 0,  "shake": 6, "color": (255, 140, 0)},
    3: {"name": "Автомат",   "price": 220, "cooldown": 100, "speed": 15, "damage": 18,  "spread": 0.09, "pellets": 1, "radius": 4, "pierce": 1, "blast": 0,  "shake": 2, "color": (60, 150, 255)},
    4: {"name": "Снайперка", "price": 350, "cooldown": 950, "speed": 24, "damage": 145, "spread": 0.0,  "pellets": 1, "radius": 5, "pierce": 4, "blast": 0,  "shake": 8, "color": (220, 80, 255)},
    5: {"name": "Плазмоган", "price": 500, "cooldown": 650, "speed": 9,  "damage": 80,  "spread": 0.05, "pellets": 1, "radius": 8, "pierce": 1, "blast": 95, "shake": 7, "color": (50, 255, 220)}
}

class Bullet:
    def __init__(self, x, y, angle, weapon, dmg_mult):
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * weapon["speed"]
        self.vy = math.sin(angle) * weapon["speed"]
        self.damage = int(weapon["damage"] * dmg_mult)
        self.color = weapon["color"]
        self.radius = weapon["radius"]
        self.pierce = weapon["pierce"]
        self.blast = weapon["blast"]
        self.hit_enemies = set()

    def move(self):
        self.x += self.vx
        self.y += self.vy

def make_bullets(x, y, target_x, target_y, weapon_id, dmg_mult):
    weapon = WEAPONS[weapon_id]
    base_angle = math.atan2(target_y - y, target_x - x)
    new_bullets = []

    for _ in range(weapon["pellets"]):
        angle = base_angle + random.uniform(-weapon["spread"], weapon["spread"])
        start_x = x + math.cos(base_angle) * 22
        start_y = y + math.sin(base_angle) * 22
        new_bullets.append(Bullet(start_x, start_y, angle, weapon, dmg_mult))

    return new_bullets
