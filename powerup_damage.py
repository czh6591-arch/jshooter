try:
    import sys
    import pygame
    import pygame.font

except ImportError as err:
    print("couldn't load module. %s" % (err))
    sys.exit(2)


class PowerupDamage(pygame.sprite.Sprite):
    """PowerupDamage class, gives double bullet size and damage for 10 seconds"""

    def __init__(self, rect, size, speed):
        self.rect = rect
        screen = pygame.display.get_surface()
        self.area = screen.get_rect()
        self.size = size
        self.speed = speed
        # Create green square surface
        self.surface = pygame.Surface((size, size))
        self.surface.fill((0, 255, 0))  # Green color

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()
