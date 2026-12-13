import math
import random
import pygame
from .weapons import WEAPONS, Bullet, make_bullets
from enemies import WIDTH, HEIGHT

UPGRADES_POOL = [
    {"id": "dmg", "title": "Бронебойные", "desc": "+20% к урону всех пушек", "color": (255, 90, 90)},
    {"id": "rate", "title": "Турбо-затвор", "desc": "+18% к скорострельности", "color": (255, 200, 50)},
    {"id": "speed", "title": "Лёгкие ноги", "desc": "+15% к скорости бега", "color": (80, 220, 255)},
    {"id": "regen", "title": "Регенерация", "desc": "+2.0 HP/сек пассивного хила", "color": (80, 255, 120)},
    {"id": "maxhp", "title": "Бронежилет", "desc": "+30 к макс. HP и лечение", "color": (100, 255, 180)},
    {"id": "multi", "title": "Двойной ствол", "desc": "+1 пуля к каждому выстрелу", "color": (200, 100, 255)}
]


class Particle:
    def __init__(self, x, y, color, speed_max=5, size=4, life=25):
        self.x = x
        self.y = y
        angle = random.uniform(0, math.tau)
        speed = random.uniform(1, speed_max)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.92
        self.vy *= 0.92
        self.life -= 1


class BlastWave:
    def __init__(self, x, y, max_radius, color):
        self.x = x
        self.y = y
        self.radius = 10
        self.max_radius = max_radius
        self.color = color
        self.life = 12

    def update(self):
        self.radius += (self.max_radius - self.radius) * 0.35
        self.life -= 1


class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.radius = 18
        self.speed = 4.5
        self.hp = 100.0
        self.max_hp = 100
        self.regen_rate = 1.5  # Базовый пассивный хилл: 1.5 HP в секунду
        self.gold = 0  # Деньги для магазина
        self.weapon_id = 1
        self.unlocked_weapons = {1}  # На старте открыт только Пистолет
        self.last_shot = 0
        self.dmg_mult = 1.0
        self.fire_rate_mult = 1.0
        self.bonus_pellets = 0

    def update_regen(self):
        # 60 кадров в секунду -> делим реген в секунду на 60
        if self.hp < self.max_hp:
            self.hp = min(float(self.max_hp), self.hp + self.regen_rate / 60.0)

    def move(self, keys):
        dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])

        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        self.x = max(self.radius, min(WIDTH - self.radius, self.x + dx * self.speed))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y + dy * self.speed))

    def shoot(self, target_x, target_y, bullets, particles):
        now = pygame.time.get_ticks()
        weapon = WEAPONS[self.weapon_id]
        actual_cooldown = weapon["cooldown"] / self.fire_rate_mult

        if now - self.last_shot >= actual_cooldown:
            self.last_shot = now
            new_bullets = make_bullets(self.x, self.y, target_x, target_y, self.weapon_id, self.dmg_mult)

            if self.bonus_pellets > 0:
                base_angle = math.atan2(target_y - self.y, target_x - self.x)
                for _ in range(self.bonus_pellets):
                    ang = base_angle + random.uniform(-0.15, 0.15)
                    sx = self.x + math.cos(base_angle) * 22
                    sy = self.y + math.sin(base_angle) * 22
                    new_bullets.append(Bullet(sx, sy, ang, weapon, self.dmg_mult))

            bullets.extend(new_bullets)

            angle = math.atan2(target_y - self.y, target_x - self.x)
            muzzle_x = self.x + math.cos(angle) * 25
            muzzle_y = self.y + math.sin(angle) * 25
            for _ in range(5):
                particles.append(Particle(muzzle_x, muzzle_y, weapon["color"], speed_max=4, size=3, life=10))

            return weapon["shake"]
        return 0

    def apply_upgrade(self, upg_id):
        if upg_id == "dmg":
            self.dmg_mult += 0.20
        elif upg_id == "rate":
            self.fire_rate_mult += 0.18
        elif upg_id == "speed":
            self.speed *= 1.15
        elif upg_id == "regen":
            self.regen_rate += 2.0
        elif upg_id == "maxhp":
            self.max_hp += 30
            self.hp = min(float(self.max_hp), self.hp + 30)
        elif upg_id == "multi":
            self.bonus_pellets += 1


def spawn_particles(particles, x, y, color, count=10, speed_max=5, life=25):
    for _ in range(count):
        particles.append(Particle(x, y, color, speed_max=speed_max, life=life))


def kill_enemy(enemy, enemies, particles, blasts, player):
    if enemy not in enemies:
        return 0
    enemies.remove(enemy)
    player.gold += enemy.gold
    spawn_particles(particles, enemy.x, enemy.y, enemy.color, 15)
    gained = 1

    if enemy.type == "bomber":
        blasts.append(BlastWave(enemy.x, enemy.y, 110, (255, 120, 20)))
        spawn_particles(particles, enemy.x, enemy.y, (255, 180, 50), 20, speed_max=7)
        for other in enemies[:]:
            if math.hypot(other.x - enemy.x, other.y - enemy.y) <= 110:
                other.hp -= 60
                if other.hp <= 0:
                    gained += kill_enemy(other, enemies, particles, blasts, player)
    return gained


def update_game_logic(player, bullets, enemy_bullets, enemies, particles, blasts, score):
    game_over = False
    shake = 0
    now = pygame.time.get_ticks()

    player.update_regen()

    for p in particles[:]:
        p.update()
        if p.life <= 0: particles.remove(p)

    for bl in blasts[:]:
        bl.update()
        if bl.life <= 0: blasts.remove(bl)

    for b in bullets[:]:
        b.move()
        if not (-50 <= b.x <= WIDTH + 50 and -50 <= b.y <= HEIGHT + 50):
            if b in bullets: bullets.remove(b)

    # Движение и попадание вражеских пуль
    for eb in enemy_bullets[:]:
        eb.move()
        if not (-50 <= eb.x <= WIDTH + 50 and -50 <= eb.y <= HEIGHT + 50):
            enemy_bullets.remove(eb)
            continue
        if math.hypot(eb.x - player.x, eb.y - player.y) < eb.radius + player.radius:
            player.hp -= eb.damage
            spawn_particles(particles, eb.x, eb.y, (255, 60, 80), 10)
            enemy_bullets.remove(eb)
            shake = max(shake, 6)
            if player.hp <= 0:
                player.hp = 0
                game_over = True

    for e in enemies[:]:
        if e not in enemies:
            continue
        e.update(player, enemy_bullets, now)

        if math.hypot(e.x - player.x, e.y - player.y) < e.radius + player.radius:
            player.hp -= e.damage
            if e.type == "bomber":
                blasts.append(BlastWave(e.x, e.y, 110, (255, 120, 20)))
            spawn_particles(particles, e.x, e.y, e.color, 14)
            enemies.remove(e)
            shake = max(shake, 8)
            if player.hp <= 0:
                player.hp = 0
                game_over = True
            continue

        for b in bullets[:]:
            if b not in bullets or id(e) in b.hit_enemies:
                continue

            if math.hypot(e.x - b.x, e.y - b.y) < e.radius + b.radius:
                b.hit_enemies.add(id(e))
                b.pierce -= 1

                # Проверка переднего щита у Щитовика (если это не взрыв плазмы)
                blocked_by_shield = False
                if e.type == "shield" and b.blast == 0:
                    hit_angle = math.atan2(b.y - e.y, b.x - e.x)
                    diff = abs((hit_angle - e.angle + math.pi) % (2 * math.pi) - math.pi)
                    if diff < 1.1:  # Сектор щита спереди (~125 градусов)
                        blocked_by_shield = True

                if blocked_by_shield:
                    # Искры от рикошета об щит, урон не проходит
                    spawn_particles(particles, b.x, b.y, (100, 200, 255), 8, speed_max=6)
                elif b.blast > 0:
                    blasts.append(BlastWave(b.x, b.y, b.blast, b.color))
                    spawn_particles(particles, b.x, b.y, b.color, 18)
                    shake = max(shake, 6)
                    for other_e in enemies[:]:
                        if math.hypot(other_e.x - b.x, other_e.y - b.y) <= b.blast:
                            other_e.hp -= b.damage
                            if other_e.hp <= 0:
                                score += kill_enemy(other_e, enemies, particles, blasts, player)
                else:
                    spawn_particles(particles, b.x, b.y, b.color, 5)
                    e.hp -= b.damage
                    if e.hp <= 0:
                        score += kill_enemy(e, enemies, particles, blasts, player)

                if b.pierce <= 0 and b in bullets:
                    bullets.remove(b)

                if e not in enemies:
                    break

    return score, game_over, shake
