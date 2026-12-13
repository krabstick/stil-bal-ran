import pygame
from techs.engine import GameEngine
from techs.mechanics import WIDTH, HEIGHT
from visual.renderer import Renderer

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("2D Шутер — Магазин, Волны и Боссы")
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)
        self.engine = GameEngine()
        self.card_rects = []
        self.shop_rects = []
        self.running = True

    def handle_events(self, mouse_pos):
        e = self.engine
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                # Открытие / закрытие магазина на B (если не открыты карточки волны)
                if event.key == pygame.K_b and not e.choosing and not e.game_over:
                    e.shop_open = not e.shop_open

                if event.key == pygame.K_ESCAPE and e.shop_open:
                    e.shop_open = False

                # Выбор карточки волны
                if e.choosing and e.card_anim >= 0.7:
                    key_map = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}
                    if event.key in key_map:
                        e.pick_card(key_map[event.key], self.card_rects)

                # Переключение купленного оружия цифрами 1-5
                elif not e.choosing and not e.shop_open:
                    weapon_keys = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3, pygame.K_4: 4, pygame.K_5: 5}
                    if event.key in weapon_keys:
                        w_id = weapon_keys[event.key]
                        if w_id in e.player.unlocked_weapons:
                            e.player.weapon_id = w_id

                if event.key == pygame.K_r and e.game_over:
                    e.reset()

            # Переключение купленного оружия колёсиком мыши
            if event.type == pygame.MOUSEWHEEL and not e.choosing and not e.shop_open and not e.game_over:
                unlocked = sorted(list(e.player.unlocked_weapons))
                idx = unlocked.index(e.player.weapon_id)
                new_idx = (idx - event.y) % len(unlocked)
                e.player.weapon_id = unlocked[new_idx]

            # Клики мышью в карточках или в магазине
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if e.choosing and e.card_anim >= 0.7:
                    for i, rect in enumerate(self.card_rects):
                        if rect.collidepoint(mouse_pos):
                            e.pick_card(i, self.card_rects)
                            break
                elif e.shop_open:
                    for item_id, rect in self.shop_rects:
                        if rect.collidepoint(mouse_pos):
                            e.buy_shop_item(item_id)
                            break

    def run(self):
        while self.running:
            self.clock.tick(60)
            mouse_pos = pygame.mouse.get_pos()
            mouse_pressed = pygame.mouse.get_pressed()[0]
            keys = pygame.key.get_pressed()

            self.handle_events(mouse_pos)
            self.engine.update(keys, mouse_pos, mouse_pressed)

            e = self.engine
            self.card_rects, self.shop_rects = self.renderer.draw_everything(
                e.player, e.bullets, e.enemy_bullets, e.enemies, e.particles, e.blasts,
                e.score, e.wave, e.wave_kills, e.wave_target,
                mouse_pos, e.game_over, e.choosing, e.cards,
                e.card_anim, e.flash, e.shake, e.shop_open
            )

        pygame.quit()

if __name__ == "__main__":
    Game().run()
