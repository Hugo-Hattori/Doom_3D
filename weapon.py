from sprite_object import *

class Weapon(AnimatedSprite):
    def __init__(self, game, path='resources/sprites/weapon/shotgun/0.png', scale = 0.4, animation_time = 90):
        import settings
        scaled_weapon = scale * (settings.HEIGHT / 900)
        super().__init__(game=game, path=path, scale=scaled_weapon, animation_time=animation_time)
        self.images = deque(
            [pg.transform.smoothscale(img, (int(self.image.get_width() * scaled_weapon),
                                            int(self.image.get_height() * scaled_weapon)))
             for img in self.images]
        )
        self.weapon_pos = (settings.HALF_WIDTH - self.images[0].get_width() // 2,
                           settings.HEIGHT - self.images[0].get_height())
        self.reloading = False
        self.num_images = len(self.images)
        self.frame_counter = 0
        self.damage = 50

    def animate_shot(self):
        if self.reloading:
            self.game.player.shot = False
            if self.animation_trigger:
                self.images.rotate(-1)
                self.image = self.images[0]
                self.frame_counter += 1
                if self.frame_counter == self.num_images:
                    self.reloading = False
                    self.frame_counter = 0

    def draw(self):
        self.game.screen.blit(self.images[0], self.weapon_pos)

    def update(self):
        self.check_animation_time()
        self.animate_shot()