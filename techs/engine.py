import random
import pygame
from enemies import spawn_enemy_for_wave
from .weapons import WEAPONS
from .mechanics import Player, UPGRADES_POOL, BlastWave, spawn_particles, update_game_logic

class GameEngine:
    def __init__(self):
        self.reset()

    def reset(self):
        self.player = Player()
        self.bullets = []
        self.enemy_bullets = []
        self.enemies = []
        self.particles = []
        self.blasts = []
        self.score = 0
        self.wave = 1
        self.wave_kills = 0
        self.wave_target = 8
        self.last_spawn = 0
        self.game_over = False
        self.choosing = False
        self.shop_open = False
        self.cards = []
        self.card_anim = 0.0
        self.flash = 0
        self.shake = 0

    def buy_shop_item(self, item_id):
        p = self.player
        # Покупка оружия (id 2..5)
        if isinstance(item_id, int) and item_id in WEAPONS:
            price = WEAPONS[item_id]["price"]
            if item_id not in p.unlocked_weapons and p.gold >= price:
                p.gold -= price
                p.unlocked_weapons.add(item_id)
                p.weapon_id = item_id
            elif item_id in p.unlocked_weapons:
                p.weapon_id = item_id
        # Покупка расходников и пассивок
        elif item_id == "heal" and p.gold >= 40 and p.hp < p.max_hp:
            p.gold -= 40
            p.hp = min(float(p.max_hp), p.hp + 45)
        elif item_id == "regen" and p.gold >= 90:
            p.gold -= 90
            p.regen_rate += 1.5

    def pick_card(self, index, card_rects):
        card = self.cards[index]
        self.player.apply_upgrade(card["id"])

        if index < len(card_rects):
            r = card_rects[index]
            spawn_particles(self.particles, r.centerx, r.centery, card["color"], count=35, speed_max=8, life=35)
            self.blasts.append(BlastWave(r.centerx, r.centery, 160, card["color"]))

        self.choosing = False
        self.wave += 1
        self.wave_kills = 0
        self.wave_target = int(self.wave_target * 1.35) + 2

    def update(self, keys, mouse_pos, mouse_pressed):
        if not self.game_over and not self.choosing and not self.shop_open:
            self.player.move(keys)

            if mouse_pressed:
                shot_shake = self.player.shoot(mouse_pos[0], mouse_pos[1], self.bullets, self.particles)
                self.shake = max(self.shake, shot_shake)

            now = pygame.time.get_ticks()
            spawn_delay = max(300, 1200 - self.wave * 80)
            if now - self.last_spawn > spawn_delay:
                self.last_spawn = now
                self.enemies.append(spawn_enemy_for_wave(self.wave))

            old_score = self.score
            self.score, self.game_over, combat_shake = update_game_logic(
                self.player, self.bullets, self.enemy_bullets, self.enemies, self.particles, self.blasts, self.score
            )
            self.shake = max(self.shake, combat_shake)
            self.wave_kills += (self.score - old_score)

            if self.wave_kills >= self.wave_target and not self.game_over:
                self.choosing = True
                self.cards = random.sample(UPGRADES_POOL, 3)
                self.card_anim = 0.0
                self.flash = 140
                self.shake = 6
                self.enemies.clear()
                self.bullets.clear()
                self.enemy_bullets.clear()
                for cx in (185, 400, 615):
                    spawn_particles(self.particles, cx, 310, (255, 220, 80), count=18, speed_max=6, life=30)

        if self.choosing:
            self.card_anim = min(1.0, self.card_anim + 0.045)
            for p in self.particles[:]:
                p.update()
                if p.life <= 0:
                    self.particles.remove(p)

        if self.flash > 0:
            self.flash = max(0, self.flash - 10)
        if self.shake > 0:
            self.shake -= 1
