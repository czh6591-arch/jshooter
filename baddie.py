try:
    import os
    import random
    import sys
    import pygame
    import pygame.font
    from pygame.locals import *

except ImportError as err:
    print("couldn't load module. %s" % (err))
    sys.exit(2)


class Baddie(pygame.sprite.Sprite):
    """Baddie class, will have the image, along with coords and abilities"""

    def __init__(self, image, rect, size, speed, surface):
        self.image = image
        self.rect = rect
        screen = pygame.display.get_surface()
        self.area = screen.get_rect()
        self.size = size
        self.speed = speed
        self.surface = surface
        self.health = self._calculate_health(size)
        self.maxHealth = self.health

    def _calculate_health(self, size):
        minSize = 15
        maxSize = 50
        minHealth = 2
        maxHealth = 10
        health = int(minHealth + (maxHealth - minHealth) * (size - minSize) / (maxSize - minSize))
        return health

    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()
