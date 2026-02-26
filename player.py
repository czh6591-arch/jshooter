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
        # 双倍子弹效果属性
        self.doubleBulletActive = False
        self.doubleBulletEndTime = 0
        self.doubleBulletDuration = 10000  # 10秒（毫秒）

    def activateDoubleBullet(self):
        """激活双倍子弹效果"""
        self.doubleBulletActive = True
        self.doubleBulletEndTime = pygame.time.get_ticks() + self.doubleBulletDuration

    def updateDoubleBulletStatus(self):
        """更新双倍子弹状态，返回剩余时间（秒）或0"""
        if self.doubleBulletActive:
            currentTime = pygame.time.get_ticks()
            if currentTime >= self.doubleBulletEndTime:
                self.doubleBulletActive = False
                return 0
            else:
                remaining = (self.doubleBulletEndTime - currentTime) / 1000.0
                return remaining
        return 0

    def getBulletDamage(self):
        """获取当前子弹伤害"""
        return 2 if self.doubleBulletActive else 1

    def getBulletSizeMultiplier(self):
        """获取子弹大小倍数"""
        return 2.0 if self.doubleBulletActive else 1.0

    def drawDoubleBulletTimer(self, surface, font, x, y):
        """绘制双倍子弹倒计时条"""
        if not self.doubleBulletActive:
            return

        remaining = self.updateDoubleBulletStatus()
        if remaining <= 0:
            return

        # 进度条参数
        barWidth = 100
        barHeight = 10
        progress = remaining / (self.doubleBulletDuration / 1000.0)

        # 绘制背景（红色）
        pygame.draw.rect(surface, (255, 0, 0), (x - barWidth//2, y, barWidth, barHeight))
        # 绘制进度（绿色）
        fillWidth = int(barWidth * progress)
        pygame.draw.rect(surface, (0, 255, 0), (x - barWidth//2, y, fillWidth, barHeight))
        # 绘制文字
        text = font.render(f"{remaining:.1f}s", True, (255, 255, 255))
        textRect = text.get_rect(center=(x, y - 10))
        surface.blit(text, textRect)

    def update(self):
        newpos = self.rect.move(self.movepos)
        if self.area.contains(newpos):
            self.rect = newpos
        pygame.event.pump()
