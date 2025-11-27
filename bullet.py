try:
    import sys
    import pygame
    import pygame.font

except ImportError as err:
    print("couldn't load module. %s" % (err))
    sys.exit(2)


class Bullet(pygame.sprite.Sprite):
    """Bullet class, will have the image, along with coords and abilities"""

    def __init__(self, image, rect, speed, surface, startx, starty, owner):
        self.image = image
        self.rect = rect
        self.speed = speed
        self.surface = surface
        self.startx = startx
        self.starty = starty
        screen = pygame.display.get_surface()
        self.area = screen.get_rect()
        self.speed = 10
        self.owner = owner
        self.skill = None  # Skill effect for this bullet
        self.penetrated_targets = []  # List of targets this bullet has already penetrated
        self.slow_duration = 2  # Duration for slow effect (seconds)
        self.explosion_radius = 30  # Radius for explosive effect

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()
