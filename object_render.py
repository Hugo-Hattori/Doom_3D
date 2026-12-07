import pygame as pg

import settings
from settings import *

class ObjectRenderer:
    def __init__(self, game):
        self.game = game
        self.screen = game.screen
        self.wall_textures = self.load_wall_textures()
        import settings
        res_scale = settings.HEIGHT / 900
        self.sky_image = self.get_texture('resources/textures/sky.png', (settings.WIDTH, settings.HALF_HEIGHT))
        self.sky_offset = 0
        self.blood_screen = self.get_texture('resources/textures/blood_screen.png', settings.RES)
        self.digit_size = int(90 * res_scale)
        self.digit_images = [self.get_texture(f'resources/textures/digits/{i}.png', [self.digit_size] * 2)
                             for i in range(11)]
        self.digits = dict(zip(map(str, range(11)), self.digit_images))
        self.game_over_image = self.get_texture('resources/textures/game_over.png', settings.RES)

    def draw(self):
        self.draw_background()
        self.render_game_objects()
        self.draw_player_health()

    def game_over(self):
        self.screen.blit(self.game_over_image, (0, 0))

    def victory(self):
        overlay = pg.Surface(settings.RES, pg.SRCALPHA)
        overlay.fill((10, 20, 15, 200))
        self.screen.blit(overlay, (0, 0))

        title_size = int(110 * (settings.HEIGHT / 900))
        sub_size = int(36 * (settings.HEIGHT / 900))
        font_title = pg.font.SysFont("arial", title_size, bold=True)
        font_sub = pg.font.SysFont("arial", sub_size)

        title_surf = font_title.render("VICTORY!", True, (60, 220, 100))
        sub_surf = font_sub.render("All enemies defeated. Closing game...", True, (230, 230, 230))

        self.screen.blit(title_surf, (settings.HALF_WIDTH - title_surf.get_width() // 2,
                                      settings.HALF_HEIGHT - title_surf.get_height()))
        self.screen.blit(sub_surf, (settings.HALF_WIDTH - sub_surf.get_width() // 2,
                                    settings.HALF_HEIGHT + 20))

    def draw_player_health(self):
        health = str(self.game.player.health)
        for i, char in enumerate(health):
            self.screen.blit(self.digits[char], (i * self.digit_size, 0))
        self.screen.blit(self.digits['10'], ((i + 1) * self.digit_size, 0))

    def player_damage(self):
        self.screen.blit(self.blood_screen, (0, 0))

    def draw_background(self):
        self.sky_offset = (self.sky_offset + 4.5 * self.game.player.rel) % settings.WIDTH
        self.screen.blit(self.sky_image, (-self.sky_offset, 0))
        self.screen.blit(self.sky_image, (-self.sky_offset + settings.WIDTH, 0))
        # floor
        pg.draw.rect(self.screen, FLOOR_COLOR, (0, settings.HALF_HEIGHT, settings.WIDTH, settings.HEIGHT))

    def render_game_objects(self):
        list_objects = sorted(self.game.raycasting.objects_to_render, key=lambda t:t[0], reverse=True)
        for depth, image, pos in list_objects:
            self.screen.blit(image, pos)

    @staticmethod
    def get_texture(path, res=(TEXTURE_SIZE, TEXTURE_SIZE)):
        texture = pg.image.load(path).convert_alpha()
        return pg.transform.scale(texture, res)

    def load_wall_textures(self):
        return {
            1: self.get_texture('resources/textures/1.png'),
            2: self.get_texture('resources/textures/2.png'),
            3: self.get_texture('resources/textures/3.png'),
            4: self.get_texture('resources/textures/4.png'),
            5: self.get_texture('resources/textures/5.png'),
        }