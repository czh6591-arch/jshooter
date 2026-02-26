try:
    import sys
    import pygame
    import pygame.font

except ImportError as err:
    print("couldn't load module. %s" % (err))
    sys.exit(2)


class Bullet(pygame.sprite.Sprite):
    """Bullet class, will have the image, along with coords and abilities"""

    def __init__(self, image, rect, speed, surface, startx, starty, owner, damage=1, bullet_scale=1):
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
        self.damage = damage
        self.bullet_scale = bullet_scale

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()
