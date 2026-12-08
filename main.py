import ctypes
import sys
import pygame as pg
import settings
from settings import *
import map as map_module
import player as player_module
import raycasting as raycasting_module
import object_render as object_render_module
import sprite_object as sprite_object_module
import object_handler as object_handler_module
import weapon as weapon_module
import sound as sound_module
import pathfinding as pathfinding_module

# Enable High-DPI awareness BEFORE pg.init() so Windows 150% scaling doesn't crop the window
if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        ctypes.windll.user32.SetProcessDPIAware()


class Game:
    def __init__(self):
        pg.init()
        self.clock = pg.time.Clock()
        self.delta_time = 1
        self.global_trigger = False
        self.global_event = pg.USEREVENT + 0
        self.mouse_captured = False

        # Show setup menu first
        (chosen_w, chosen_h), chosen_sens = self.setup_menu()
        self.apply_settings(chosen_w, chosen_h, chosen_sens)

        # Lock cursor & enable relative mouse mode once gameplay starts
        self.set_mouse_capture(True)
        self.new_game()

    def set_mouse_capture(self, captured: bool) -> None:
        """Locks cursor inside window and enables SDL relative mouse mode for 360° rotation."""
        self.mouse_captured = captured
        pg.event.set_grab(captured)
        pg.mouse.set_visible(not captured)
        pg.mouse.get_rel()  # Flush accumulated delta so camera doesn't jump

    def setup_menu(self):
        menu_screen = pg.display.set_mode((800, 620))
        pg.display.set_caption("Doom 3D - Game Setup")
        self.set_mouse_capture(False)

        font_title = pg.font.SysFont("arial", 38, bold=True)
        font_section = pg.font.SysFont("arial", 22, bold=True)
        font_item = pg.font.SysFont("arial", 26)
        font_hint = pg.font.SysFont("arial", 18)

        resolutions = settings.AVAILABLE_RESOLUTIONS
        sensitivities = settings.AVAILABLE_SENSIBILITIES
        res_idx = 2   # Default: 1600 x 900
        sens_idx = 1  # Default: Medium
        focus_row = 0

        while True:
            menu_screen.fill((20, 20, 25))
            title_surf = font_title.render("DOOM 3D - SETUP", True, (220, 50, 50))
            menu_screen.blit(title_surf, (400 - title_surf.get_width() // 2, 35))

            res_header = font_section.render("RESOLUTION", True, (180, 180, 190))
            menu_screen.blit(res_header, (400 - res_header.get_width() // 2, 100))

            mouse_pos = pg.mouse.get_pos()
            res_rects = []

            for i, (w, h) in enumerate(resolutions):
                rect = pg.Rect(250, 135 + i * 55, 300, 44)
                res_rects.append((rect, i))
                if rect.collidepoint(mouse_pos):
                    focus_row = i

                is_selected = (i == res_idx)
                is_focused = (focus_row == i)
                bg_color = (180, 40, 40) if is_selected else (45, 45, 55)
                border_color = (255, 220, 100) if is_focused else bg_color

                pg.draw.rect(menu_screen, bg_color, rect, border_radius=8)
                pg.draw.rect(menu_screen, border_color, rect, width=2, border_radius=8)
                label = font_item.render(f"{w} x {h}", True, (255, 255, 255))
                menu_screen.blit(label, (rect.centerx - label.get_width() // 2,
                                         rect.centery - label.get_height() // 2))

            sens_row_idx = len(resolutions)
            sens_header = font_section.render("MOUSE SENSITIVITY", True, (180, 180, 190))
            menu_screen.blit(sens_header, (400 - sens_header.get_width() // 2, 375))

            sens_rect = pg.Rect(250, 410, 300, 48)
            if sens_rect.collidepoint(mouse_pos):
                focus_row = sens_row_idx

            sens_focused = (focus_row == sens_row_idx)
            pg.draw.rect(menu_screen, (55, 55, 70), sens_rect, border_radius=8)
            pg.draw.rect(menu_screen, (255, 220, 100) if sens_focused else (90, 90, 110),
                         sens_rect, width=2, border_radius=8)

            sens_name, sens_val = sensitivities[sens_idx]
            sens_label = font_item.render(f"<{sens_name}>", True, (255, 255, 255))
            menu_screen.blit(sens_label, (sens_rect.centerx - sens_label.get_width() // 2,
                                          sens_rect.centery - sens_label.get_height() // 2))

            start_rect = pg.Rect(275, 485, 250, 50)
            start_hover = start_rect.collidepoint(mouse_pos)
            pg.draw.rect(menu_screen, (40, 160, 70) if start_hover else (30, 130, 55),
                         start_rect, border_radius=8)
            start_label = font_item.render("START GAME", True, (255, 255, 255))
            menu_screen.blit(start_label, (start_rect.centerx - start_label.get_width() // 2,
                                           start_rect.centery - start_label.get_height() // 2))

            hint_surf = font_hint.render("UP/DOWN: Navigate | LEFT/RIGHT: Change Sensitivity | ENTER/Click: Start",
                                         True, (150, 150, 150))
            menu_screen.blit(hint_surf, (400 - hint_surf.get_width() // 2, 565))

            pg.display.flip()
            self.clock.tick(60)

            for event in pg.event.get():
                if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                    pg.quit()
                    sys.exit()
                elif event.type == pg.KEYDOWN:
                    if event.key == pg.K_UP:
                        focus_row = (focus_row - 1) % (sens_row_idx + 1)
                        if focus_row < len(resolutions):
                            res_idx = focus_row
                    elif event.key == pg.K_DOWN:
                        focus_row = (focus_row + 1) % (sens_row_idx + 1)
                        if focus_row < len(resolutions):
                            res_idx = focus_row
                    elif event.key == pg.K_LEFT and focus_row == sens_row_idx:
                        sens_idx = (sens_idx - 1) % len(sensitivities)
                    elif event.key == pg.K_RIGHT and focus_row == sens_row_idx:
                        sens_idx = (sens_idx + 1) % len(sensitivities)
                    elif event.key in (pg.K_RETURN, pg.K_KP_ENTER):
                        return resolutions[res_idx], sensitivities[sens_idx][1]
                elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    for rect, idx in res_rects:
                        if rect.collidepoint(event.pos):
                            res_idx = idx
                    if sens_rect.collidepoint(event.pos):
                        if event.pos[0] < sens_rect.centerx:
                            sens_idx = (sens_idx - 1) % len(sensitivities)
                        else:
                            sens_idx = (sens_idx + 1) % len(sensitivities)
                    if start_rect.collidepoint(event.pos):
                        return resolutions[res_idx], sensitivities[sens_idx][1]

    def apply_settings(self, width, height, sensibility):
        settings.set_resolution(width, height)
        settings.set_mouse_sensibility(sensibility)
        for mod in (player_module, raycasting_module, object_render_module,
                    sprite_object_module, object_handler_module, weapon_module,
                    sound_module, pathfinding_module):
            for key, val in vars(settings).items():
                if key.isupper():
                    setattr(mod, key, val)

        pg.display.quit()
        pg.display.init()
        pg.time.set_timer(self.global_event, 40)
        self.screen = pg.display.set_mode(settings.RES, pg.SCALED)

    def new_game(self):
        self.victory_timer = None
        self.map = map_module.Map(self)
        self.player = player_module.Player(self)
        self.object_renderer = object_render_module.ObjectRenderer(self)
        self.raycasting = raycasting_module.RayCasting(self)
        self.object_handler = object_handler_module.ObjectHandler(self)
        self.weapon = weapon_module.Weapon(self)
        self.sound = sound_module.Sound(self)
        self.pathfinding = pathfinding_module.Pathfinding(self)

    def update(self):
        self.player.update()
        self.raycasting.update()
        self.object_handler.update()
        self.weapon.update()
        self.check_victory()
        pg.display.flip()
        self.delta_time = self.clock.tick(settings.FPS)
        pg.display.set_caption(f'{self.clock.get_fps():.1f}')

    def draw(self):
        if settings.PROJECTION_MODE == '3D':
            self.object_renderer.draw()
            self.weapon.draw()

        if settings.PROJECTION_MODE == '2D':
            self.screen.fill('BLACK')
            self.map.draw()
            self.player.draw_player()

    def check_events(self):
        self.global_trigger = False
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
            elif event.type == self.global_event:
                self.global_trigger = True
            elif event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                self.set_mouse_capture(not self.mouse_captured)
            elif event.type == pg.MOUSEBUTTONDOWN and not self.mouse_captured:
                self.set_mouse_capture(True)
            elif event.type == pg.WINDOWFOCUSLOST:
                self.set_mouse_capture(False)
            elif self.mouse_captured:
                self.player.single_fire_event(event)

    def check_victory(self):
        if all(not npc.alive for npc in self.object_handler.npc_list):
            if self.victory_timer is None:
                self.victory_timer = pg.time.get_ticks()
            elif pg.time.get_ticks() - self.victory_timer > 1200:
                self.object_renderer.victory()
                pg.display.flip()
                pg.time.delay(2500)
                pg.quit()
                sys.exit()

    def run_game(self):
        while True:
            self.check_events()
            self.update()
            self.draw()


if __name__ == "__main__":
    game = Game()
    game.run_game()