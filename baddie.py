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
        # 根据体型设置血量：体型越大，血量越高
        # 最小体型15对应3点血量，最大体型50对应10点血量
        self.maxHealth = max(3, int(size / 5))
        self.health = self.maxHealth

    def takeDamage(self, damage):
        """受到伤害，返回是否死亡"""
        self.health -= damage
        return self.health <= 0

    def drawHealthBar(self, surface):
        """绘制血条在敌人上方"""
        barWidth = self.size
        barHeight = 5
        barX = self.rect.x
        barY = self.rect.y - 10

        # 红色背景（总血量）
        pygame.draw.rect(surface, (255, 0, 0), (barX, barY, barWidth, barHeight))
        # 绿色填充（当前血量）
        healthWidth = int(barWidth * (self.health / self.maxHealth))
        if healthWidth > 0:
            pygame.draw.rect(surface, (0, 255, 0), (barX, barY, healthWidth, barHeight))

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()
