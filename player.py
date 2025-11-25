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

    def __init__(self):
        self.image, self.rect = loader.load_png("player.png")
        screen = pygame.display.get_surface()
        self.isShooting = False
        self.area = screen.get_rect()
        self.speed = 10
        self.type = "normal"  # bullet type
        self.heat = 0  # current heat level
        self.max_heat = 100  # maximum heat level
        self.heat_per_shot = 8  # heat added per shot
        self.heat_cooldown = 12  # heat cooldown per second
        self.is_overheated = False  # whether weapon is overheated
        self.overheat_cooldown = 3000  # overheat cooldown in milliseconds
        self.overheat_start_time = 0  # time when overheat started
        self.active_skill = None  # currently active skill

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()

    def updateHeat(self, time_passed):
        """Update weapon heat and handle overheating"""
        if self.is_overheated:
            # Check if overheat cooldown has passed
            if pygame.time.get_ticks() - self.overheat_start_time >= self.overheat_cooldown:
                self.is_overheated = False
                self.heat = 0
        else:
            # Cool down heat over time
            self.heat = max(0, self.heat - self.heat_cooldown * (time_passed / 1000.0))

    def addHeat(self):
        """Add heat to weapon and check for overheating"""
        self.heat += self.heat_per_shot
        if self.heat >= self.max_heat:
            self.is_overheated = True
            self.overheat_start_time = pygame.time.get_ticks()
