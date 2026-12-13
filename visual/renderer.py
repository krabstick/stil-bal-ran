import math
import random
import pygame
from techs.weapons import WEAPONS

BG_COLOR = (25, 25, 32)
WHITE = (255, 255, 255)
RED = (220, 50, 50)
GREEN = (50, 200, 80)
GOLD = (255, 215, 40)
GRAY = (100, 100, 110)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.canvas = pygame.Surface((self.width, self.height))
        self.font = pygame.font.SysFont("arial", 20, bold=True)
        self.small_font = pygame.font.SysFont("arial", 16)
        self.big_font = pygame.font.SysFont("arial", 42, bold=True)

    def draw_player(self, player, mouse_pos):
        angle = math.atan2(mouse_pos[1] - player.y, mouse_pos[0] - player.x)
        gun_x = player.x + math.cos(angle) * 26
        gun_y = player.y + math.sin(angle) * 26

        pygame.draw.line(self.canvas, GRAY, (player.x, player.y), (gun_x, gun_y), 8)
        pygame.draw.circle(self.canvas, GREEN, (int(player.x), int(player.y)), player.radius)
        pygame.draw.circle(self.canvas, WHITE, (int(player.x), int(player.y)), player.radius, 2)

    def draw_enemies(self, enemies):
        for e in enemies:
            pygame.draw.circle(self.canvas, e.color, (int(e.x), int(e.y)), e.radius)
            if e.type == "tank":
                pygame.draw.circle(self.canvas, WHITE, (int(e.x), int(e.y)), e.radius, 3)
            elif e.type == "bomber":
                pulse = 4 + int(math.sin(pygame.time.get_ticks() * 0.02) * 3)
                pygame.draw.circle(self.canvas, (255, 255, 100), (int(e.x), int(e.y)), max(2, pulse))
            elif e.type == "shield":
                rect = pygame.Rect(e.x - e.radius - 5, e.y - e.radius - 5, (e.radius + 5) * 2, (e.radius + 5) * 2)
                pygame.draw.arc(self.canvas, (140, 220, 255), rect, -e.angle - 1.1, -e.angle + 1.1, 4)
            elif e.type == "shooter":
                gx = e.x + math.cos(e.angle) * (e.radius + 7)
                gy = e.y + math.sin(e.angle) * (e.radius + 7)
                pygame.draw.line(self.canvas, WHITE, (e.x, e.y), (gx, gy), 5)

            if e.hp < e.max_hp:
                bar_w = max(24, e.radius * 2)
                hp_pct = max(0, e.hp / e.max_hp)
                pygame.draw.rect(self.canvas, (60, 0, 0), (e.x - bar_w // 2, e.y - e.radius - 10, bar_w, 4))
                pygame.draw.rect(self.canvas, GREEN, (e.x - bar_w // 2, e.y - e.radius - 10, bar_w * hp_pct, 4))

    def draw_effects(self, particles, blasts):
        for bl in blasts:
            pygame.draw.circle(self.canvas, bl.color, (int(bl.x), int(bl.y)), int(bl.radius), 3)
        for p in particles:
            radius = max(1, int(p.size * (p.life / p.max_life)))
            pygame.draw.circle(self.canvas, p.color, (int(p.x), int(p.y)), radius)

    def draw_ui(self, player, score, wave, wave_kills, wave_target, game_over):
        weapon = WEAPONS[player.weapon_id]
        hp_int = int(math.ceil(player.hp))
        hp_text = self.font.render(f"HP: {hp_int}/{player.max_hp} (+{player.regen_rate:.1f}/с)", True,
                                   GREEN if hp_int > 30 else RED)
        gold_text = self.font.render(f"Золото: ${player.gold}  [B - Магазин]", True, GOLD)
        wave_text = self.font.render(f"Волна {wave} ({wave_kills}/{wave_target})", True, (255, 220, 100))
        score_text = self.font.render(f"Убито: {score}", True, WHITE)

        unlocked_str = " | ".join([f"[{wid}]{WEAPONS[wid]['name']}" for wid in sorted(player.unlocked_weapons)])
        weapon_text = self.font.render(f"В руках: {weapon['name']}   ({unlocked_str})", True, weapon["color"])

        self.canvas.blit(hp_text, (15, 15))
        self.canvas.blit(gold_text, (15, 42))
        self.canvas.blit(wave_text, (self.width // 2 - wave_text.get_width() // 2, 15))
        self.canvas.blit(score_text, (self.width - score_text.get_width() - 15, 15))
        self.canvas.blit(weapon_text, (15, self.height - 35))

        if game_over:
            over_text = self.big_font.render("ИГРА ОКОНЧЕНА", True, RED)
            restart_text = self.font.render("Нажми R для рестарта", True, WHITE)
            self.canvas.blit(over_text, (self.width // 2 - over_text.get_width() // 2, self.height // 2 - 40))
            self.canvas.blit(restart_text, (self.width // 2 - restart_text.get_width() // 2, self.height // 2 + 20))

    def draw_shop(self, player, mouse_pos):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.canvas.blit(overlay, (0, 0))

        title = self.big_font.render("МАГАЗИН АРСЕНАЛА", True, GOLD)
        sub = self.font.render(f"Твой баланс: ${player.gold}   (Нажми B или ESC чтобы закрыть)", True, WHITE)
        self.canvas.blit(title, (self.width // 2 - title.get_width() // 2, 40))
        self.canvas.blit(sub, (self.width // 2 - sub.get_width() // 2, 95))

        items = [
            (2, f"Дробовик (6 дробинок)", WEAPONS[2]["price"], WEAPONS[2]["color"]),
            (3, f"Автомат (скорострельный)", WEAPONS[3]["price"], WEAPONS[3]["color"]),
            (4, f"Снайперка (пробивает 4 цели)", WEAPONS[4]["price"], WEAPONS[4]["color"]),
            (5, f"Плазмоган (взрыв по площади)", WEAPONS[5]["price"], WEAPONS[5]["color"]),
            ("heal", "Аптечка (+45 HP сейчас)", 40, GREEN),
            ("regen", "Пассивный хилл (+1.5 HP/сек)", 90, (100, 255, 180))
        ]

        shop_rects = []
        start_y = 145
        for i, (item_id, label, price, color) in enumerate(items):
            rect = pygame.Rect(160, start_y + i * 64, 480, 52)
            shop_rects.append((item_id, rect))
            hovered = rect.collidepoint(mouse_pos)

            owned = isinstance(item_id, int) and item_id in player.unlocked_weapons
            can_buy = player.gold >= price and not owned

            bg = (55, 55, 72) if hovered else (36, 36, 46)
            border = color if (owned or can_buy) else GRAY
            pygame.draw.rect(self.canvas, bg, rect, border_radius=10)
            pygame.draw.rect(self.canvas, border, rect, 3 if hovered else 2, border_radius=10)

            name_surf = self.font.render(label, True, color if (owned or can_buy) else GRAY)
            self.canvas.blit(name_surf, (rect.x + 18, rect.y + 14))

            if owned:
                status = "КУПЛЕНО (Взять)" if player.weapon_id != item_id else "В РУКАХ"
                st_color = GREEN
            else:
                status = f"${price}"
                st_color = GOLD if can_buy else RED

            st_surf = self.font.render(status, True, st_color)
            self.canvas.blit(st_surf, (rect.right - st_surf.get_width() - 18, rect.y + 14))

        return shop_rects

    def draw_upgrade_cards(self, cards, mouse_pos, anim_progress, flash_alpha):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, int(185 * anim_progress)))
        self.canvas.blit(overlay, (0, 0))

        if flash_alpha > 0:
            flash = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            flash.fill((255, 230, 120, flash_alpha))
            self.canvas.blit(flash, (0, 0))

        title = self.big_font.render("ВЫБЕРИ УЛУЧШЕНИЕ:", True, (255, 230, 100))
        self.canvas.blit(title, (self.width // 2 - title.get_width() // 2, int(75 - (1 - anim_progress) * 40)))

        card_w, card_h = 210, 260
        gap = 30
        start_x = (self.width - (card_w * 3 + gap * 2)) // 2
        card_rects = []

        for i, card in enumerate(cards):
            delay = i * 0.15
            p = max(0.0, min(1.0, (anim_progress - delay) / (1.0 - delay)))
            ease = 1 - (1 - p) ** 3

            x = start_x + i * (card_w + gap)
            base_y = 180 + int((1 - ease) * 350)
            rect = pygame.Rect(x, base_y, card_w, card_h)
            hovered = rect.collidepoint(mouse_pos) and anim_progress >= 0.8

            if hovered:
                rect.y -= 14
                glow = pygame.Surface((card_w + 16, card_h + 16), pygame.SRCALPHA)
                pygame.draw.rect(glow, (*card["color"], 65), glow.get_rect(), border_radius=18)
                self.canvas.blit(glow, (rect.x - 8, rect.y - 8))

            card_rects.append(rect)

            bg = (55, 55, 72) if hovered else (38, 38, 48)
            pygame.draw.rect(self.canvas, bg, rect, border_radius=12)
            pygame.draw.rect(self.canvas, card["color"], rect, 4 if hovered else 2, border_radius=12)

            num_txt = self.font.render(f"[{i + 1}]", True, card["color"])
            name_txt = self.font.render(card["title"], True, WHITE)
            self.canvas.blit(num_txt, (rect.x + card_w // 2 - num_txt.get_width() // 2, rect.y + 20))
            self.canvas.blit(name_txt, (rect.x + card_w // 2 - name_txt.get_width() // 2, rect.y + 70))

            words = card["desc"].split(" ")
            line = ""
            line_y = rect.y + 130
            for w in words:
                if len(line + w) > 18:
                    desc_txt = self.small_font.render(line, True, (200, 200, 210))
                    self.canvas.blit(desc_txt, (rect.x + card_w // 2 - desc_txt.get_width() // 2, line_y))
                    line = w + " "
                    line_y += 22
                else:
                    line += w + " "
            if line:
                desc_txt = self.small_font.render(line, True, (200, 200, 210))
                self.canvas.blit(desc_txt, (rect.x + card_w // 2 - desc_txt.get_width() // 2, line_y))

        return card_rects

    def draw_everything(self, player, bullets, enemy_bullets, enemies, particles, blasts, score, wave, wave_kills,
                        wave_target, mouse_pos, game_over, choosing_upgrade, cards, anim_progress, flash_alpha, shake,
                        shop_open):
        self.canvas.fill(BG_COLOR)

        for b in bullets:
            pygame.draw.circle(self.canvas, b.color, (int(b.x), int(b.y)), b.radius)

        for eb in enemy_bullets:
            pygame.draw.circle(self.canvas, (255, 60, 80), (int(eb.x), int(eb.y)), eb.radius)
            pygame.draw.circle(self.canvas, WHITE, (int(eb.x), int(eb.y)), 2)

        self.draw_enemies(enemies)
        self.draw_player(player, mouse_pos)
        self.draw_ui(player, score, wave, wave_kills, wave_target, game_over)

        card_rects = []
        shop_rects = []

        if choosing_upgrade:
            card_rects = self.draw_upgrade_cards(cards, mouse_pos, anim_progress, flash_alpha)
        elif shop_open:
            shop_rects = self.draw_shop(player, mouse_pos)

        self.draw_effects(particles, blasts)

        offset_x = random.randint(-shake, shake) if shake > 0 else 0
        offset_y = random.randint(-shake, shake) if shake > 0 else 0
        self.screen.fill((0, 0, 0))
        self.screen.blit(self.canvas, (offset_x, offset_y))
        pygame.display.flip()

        return card_rects, shop_rects
