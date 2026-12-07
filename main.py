import pygame as pg
import sys
import settings
import map as map_module
import player as player_module
import raycasting as raycasting_module
import object_render as object_render_module
import sprite_object as sprite_object_module
import object_handler as object_handler_module
import weapon as weapon_module
import sound as sound_module
import pathfinding as pathfinding_module


class Game:
    def __init__(self):
        pg.init()
        self.clock = pg.time.Clock()
        self.delta_time = 1
        self.global_trigger = False
        self.global_event = pg.USEREVENT + 0
        pg.time.set_timer(self.global_event, 40)

        # Show resolution menu before initializing game objects
        chosen_w, chosen_h = self.select_resolution_menu()
        self.apply_resolution(chosen_w, chosen_h)

        pg.mouse.set_visible(False)
        pg.event.set_grab(True)
        self.new_game()

    def select_resolution_menu(self):
        menu_screen = pg.display.set_mode((800, 600))
        pg.display.set_caption("Doom 3D - Select Resolution")
        pg.mouse.set_visible(True)
        pg.event.set_grab(False)

        font_title = pg.font.SysFont("arial", 42, bold=True)
        font_item = pg.font.SysFont("arial", 30)
        font_hint = pg.font.SysFont("arial", 20)

        resolutions = settings.AVAILABLE_RESOLUTIONS
        selected = 2  # Default highlight: 1600x900

        while True:
            menu_screen.fill((20, 20, 25))
            title_surf = font_title.render("SELECT RESOLUTION", True, (220, 50, 50))
            menu_screen.blit(title_surf, (400 - title_surf.get_width() // 2, 80))

            mouse_pos = pg.mouse.get_pos()
            option_rects = []

            for i, (w, h) in enumerate(resolutions):
                rect = pg.Rect(250, 190 + i * 65, 300, 50)
                option_rects.append((rect, i))
                if rect.collidepoint(mouse_pos):
                    selected = i

                is_selected = (i == selected)
                bg_color = (180, 40, 40) if is_selected else (45, 45, 55)
                text_color = (255, 255, 255) if is_selected else (190, 190, 190)

                pg.draw.rect(menu_screen, bg_color, rect, border_radius=8)
                label = font_item.render(f"{w} x {h}", True, text_color)
                menu_screen.blit(label, (rect.centerx - label.get_width() // 2,
                                         rect.centery - label.get_height() // 2))

            hint_surf = font_hint.render("Use UP/DOWN + ENTER or Click to Start", True, (150, 150, 150))
            menu_screen.blit(hint_surf, (400 - hint_surf.get_width() // 2, 500))

            pg.display.flip()
            self.clock.tick(60)

            for event in pg.event.get():
                if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                    pg.quit()
                    sys.exit()
                elif event.type == pg.KEYDOWN:
                    if event.key == pg.K_UP:
                        selected = (selected - 1) % len(resolutions)
                    elif event.key == pg.K_DOWN:
                        selected = (selected + 1) % len(resolutions)
                    elif event.key in (pg.K_RETURN, pg.K_KP_ENTER):
                        return resolutions[selected]
                elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    for rect, idx in option_rects:
                        if rect.collidepoint(event.pos):
                            return resolutions[idx]

    def apply_resolution(self, width, height):
        settings.set_resolution(width, height)
        # Sync updated constants into modules that used `from settings import *`
        for mod in (player_module, raycasting_module, object_render_module,
                    sprite_object_module, object_handler_module, weapon_module,
                    sound_module, pathfinding_module):
            for key, val in vars(settings).items():
                if key.isupper():
                    setattr(mod, key, val)

        # Reset display subsystem before switching from unscaled menu to pg.SCALED
        pg.display.quit()
        pg.display.init()
        pg.time.set_timer(self.global_event, 40)
        self.screen = pg.display.set_mode(settings.RES, pg.SCALED)

    def new_game(self):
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
        pg.display.flip()
        self.delta_time = self.clock.tick(settings.FPS)
        pg.display.set_caption(f'{self.clock.get_fps() :.1f}')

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
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                pg.quit()
                sys.exit()
            elif event.type == self.global_event:
                self.global_trigger = True
            self.player.single_fire_event(event)

    def run_game(self):
        while True:
            self.check_events()
            self.update()
            self.draw()

if __name__ == "__main__":
    game = Game()
    game.run_game()
