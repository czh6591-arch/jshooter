try:
    import pygame, random, sys
    import pygame.font
    from pygame.locals import *
    import os
    import loader as loader
except ImportError as err:
    print("couldn't load module. %s" % (err))
    sys.exit(2)


class Player(pygame.sprite.Sprite):
    """Player class, will have the image, along with coords and abilities"""

    BIG_BULLET_DURATION = 10.0

    def __init__(self):
        self.image, self.rect = loader.load_png("player.png")
        screen = pygame.display.get_surface()
        self.isShooting = False
        self.area = screen.get_rect()
        self.speed = 10
        self.type = "normal"  # bullet type
        self.isBigBulletMode = False
        self.bigBulletRemainingTime = 0.0

    def activate_big_bullet(self):
        self.isBigBulletMode = True
        self.bigBulletRemainingTime = self.BIG_BULLET_DURATION

    def update_big_bullet_timer(self, delta_time):
        if self.isBigBulletMode and self.bigBulletRemainingTime > 0:
            self.bigBulletRemainingTime -= delta_time
            if self.bigBulletRemainingTime <= 0:
                self.isBigBulletMode = False
                self.bigBulletRemainingTime = 0.0

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()
