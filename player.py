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
        # Heat system attributes
        self.heat = 0  # Current heat level
        self.max_heat = 100  # Maximum heat capacity
        self.heat_increase_per_shot = 8  # Heat increase per bullet fired
        self.heat_cooldown_rate = 12  # Heat decrease per second
        self.is_overheated = False  # Flag indicating if weapon is overheated
        self.overheat_cooldown_time = 3  # Time to cool down from overheat (seconds)
        self.overheat_timer = 0  # Timer for overheat cooldown
        # Skill system attributes
        self.active_skill = None  # Currently active skill
        self.available_skills = ["penetrating", "slow", "explosive"]  # Available skills

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()
