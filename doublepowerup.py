try:
    import sys
    import pygame
    import pygame.font

except ImportError as err:
    print("couldn't load module. %s" % (err))
    sys.exit(2)


class DoublePowerup(pygame.sprite.Sprite):
    """Double Powerup class - green square that gives double bullet size and damage"""

    def __init__(self, rect, size, speed):
        pygame.sprite.Sprite.__init__(self)
        self.size = size
        self.rect = rect
        self.speed = speed
        screen = pygame.display.get_surface()
        self.area = screen.get_rect()
        
        # Create green square surface
        self.surface = pygame.Surface((size, size))
        self.surface.fill((0, 255, 0))
        self.image = self.surface

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()
