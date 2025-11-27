""" Main file for my first python project, a top down shmup """
try:
    import random
    import os
    import sys
    import pygame
    import pygame.font
    from pygame.locals import *
    import player
    import baddie
    import bullet
    import powerup
    import proxy
    import loader as loader
    import proxyexplosion
    from vector2 import Vector2
    import parallax
except ImportError as err:
    print("couldn't load module. %s" % (err))
    sys.exit(2)

pygame.init()
WINDOWWIDTH = 1024
WINDOWHEIGHT = 768
RESOLUTION = (1024, 768)
TEXTCOLOR = (255, 255, 255)
background = pygame.Surface(RESOLUTION)
BACKGROUNDCOLOR = (0, 0, 0)
FPS = 60
BADDIEMINSIZE = 15
BADDIEMAXSIZE = 50
BADDIEMINSPEED = 1
BADDIEMAXSPEED = 8
ADDNEWBADDIERATE = 6
SHOTTHROTTLE = 5
BULLETSPEED = 10
bulletSize = 10
POWERUPRATE = 100
POWERUPTYPES = ["normal", "random", "wave", "ricochet"]


def terminate():
    pygame.quit()
    sys.exit()


def waitForPlayerToPressKey():
    while True:
        for event in pygame.event.get():
            if event.type == QUIT:
                terminate()
            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:  # pressing escape quits
                    terminate()
                return


def pauseGame():
    # Get current time to calculate pause duration
    start_pause_time = pygame.time.get_ticks()
    
    while True:
        e = pygame.event.wait()
        if e.type in (pygame.QUIT, pygame.KEYDOWN):
            # Calculate pause duration in seconds
            pause_duration = (pygame.time.get_ticks() - start_pause_time) / 1000.0
            return pause_duration

def showSkillSelection(player):
    """Show the skill selection interface"""
    # 使用支持中文的字体，如果找不到则使用默认字体
    try:
        skill_font = pygame.font.Font("data/msyh.ttc", 24)  # 微软雅黑
        title_font = pygame.font.Font("data/msyh.ttc", 36)
    except:
        skill_font = pygame.font.Font(pygame.font.get_default_font(), 24)
        title_font = pygame.font.Font(pygame.font.get_default_font(), 36)
    
    # Skill options
    skills = [
        ("1 - 穿透子弹 (Penetrating)", "penetrating"),
        ("2 - 减速子弹 (Slow)", "slow"),
        ("3 - 爆炸弹 (Explosive)", "explosive"),
        ("4 - 无技能 (None)", None)
    ]
    
    while True:
        # Draw background
        windowSurface.fill(BACKGROUNDCOLOR)
        
        # Draw title
        drawText("选择技能", title_font, windowSurface, WINDOWWIDTH/2 - 100, WINDOWHEIGHT/2 - 100)
        drawText("(Select Skill)", title_font, windowSurface, WINDOWWIDTH/2 - 100, WINDOWHEIGHT/2 - 60)
        
        # Draw skills
        skill_names = [
            "1 - 穿透子弹",
            "2 - 减速子弹", 
            "3 - 爆炸弹",
            "4 - 无技能"
        ]
        for i, (text, skill) in enumerate(zip(skill_names, skills)):
            y_pos = WINDOWHEIGHT/2 - 20 + i * 40
            if player.active_skill == skill[1]:
                # Highlight active skill
                pygame.draw.rect(windowSurface, (255, 255, 0), (WINDOWWIDTH/2 - 150, y_pos - 5, 300, 30))
                drawText(text, skill_font, windowSurface, WINDOWWIDTH/2 - 140, y_pos, (0, 0, 0))
            else:
                drawText(text, skill_font, windowSurface, WINDOWWIDTH/2 - 140, y_pos)
        
        pygame.display.update()
        
        # Handle events
        for event in pygame.event.get():
            if event.type == QUIT:
                terminate()
            if event.type == KEYDOWN:
                if event.key == K_1:
                    player.active_skill = "penetrating"
                    return
                elif event.key == K_2:
                    player.active_skill = "slow"
                    return
                elif event.key == K_3:
                    player.active_skill = "explosive"
                    return
                elif event.key == K_4:
                    player.active_skill = None
                    return
                elif event.key == K_ESCAPE or event.key == K_TAB:
                    return


def playerHasHitBaddie(playerRect, baddies):
    for b in baddies:
        if playerRect.colliderect(b.rect):
            return True
    return False


def bulletHasHitBaddie(bullet, baddie):
    if bullet.rect.colliderect(baddie.rect):
        return True
    return False

def applyBulletSkill(bullet, baddie, baddies, bullets, score, time_passed_seconds):
    """Apply the skill effect of a bullet when it hits a baddie"""
    if bullet.skill == "penetrating":
        # Penetrating bullet can pass through multiple targets
        if baddie not in bullet.penetrated_targets:
            bullet.penetrated_targets.append(baddie)
            score += 100
            baddies.remove(baddie)
        # Don't remove the bullet, let it continue
        return score, False  # False means don't remove the bullet
    
    elif bullet.skill == "slow":
        # 减速子弹：子弹自身速度较慢，但击中敌人时正常消灭敌人
        score += 100
        baddies.remove(baddie)
        return score, True  # True means remove the bullet
    
    elif bullet.skill == "explosive":
        # Explosive bullet damages all baddies in radius
        explosion_rect = pygame.Rect(
            bullet.rect.centerx - bullet.explosion_radius,
            bullet.rect.centery - bullet.explosion_radius,
            bullet.explosion_radius * 2,
            bullet.explosion_radius * 2
        )
        
        # 统计爆炸范围内的敌人数量
        enemies_destroyed = 0
        for b in baddies[:]:
            if explosion_rect.colliderect(b.rect):
                score += 100
                baddies.remove(b)
                enemies_destroyed += 1
        
        # 爆炸子弹无论是否击中敌人都要移除
        return score, True  # True means remove the bullet
    
    # Default behavior for no skill
    score += 100
    baddies.remove(baddie)
    return score, True


def proxyExplosionHitBaddie(proxyExplosion, baddie):
    if proxyExplosion.rect.colliderect(baddie.rect):
        return True
    return False


def playerHasHitPowerup(player, powerup):
    if player.rect.colliderect(powerup.rect):
        return True
    return False


def proxyHasHitPowerup(proxy, powerup):
    if proxy.rect.colliderect(powerup.rect):
        return True
    return False


def drawText(text, font, surface, x, y, color=TEXTCOLOR):
    textobj = font.render(text, 1, color)
    textrect = textobj.get_rect()
    textrect.topleft = (x, y)
    surface.blit(textobj, textrect)

def drawHeatBar(player, surface):
    """Draw the heat bar on the screen"""
    bar_width = 300
    bar_height = 20
    x = WINDOWWIDTH/2 - bar_width/2
    y = 10
    
    # Draw background bar
    pygame.draw.rect(surface, (50, 50, 50), (x, y, bar_width, bar_height))
    
    # Draw heat level
    heat_percentage = player.heat / player.max_heat
    heat_width = int(bar_width * heat_percentage)
    
    # Change color based on heat level
    if heat_percentage < 0.7:
        bar_color = (0, 255, 0)  # Green
    elif heat_percentage < 0.9:
        bar_color = (255, 255, 0)  # Yellow
    else:
        bar_color = (255, 0, 0)  # Red
    
    pygame.draw.rect(surface, bar_color, (x, y, heat_width, bar_height))
    
    # Draw border
    pygame.draw.rect(surface, (255, 255, 255), (x, y, bar_width, bar_height), 2)
    
    # Draw heat text
    heat_text = f"Heat: {int(player.heat)}/{player.max_heat}"
    font = pygame.font.Font("data/freesansbold.ttf", 14)
    drawText(heat_text, font, surface, x + bar_width + 10, y + 2)
    
    # Draw overheated indicator
    if player.is_overheated:
        overheat_text = f"Overheated! Cooling down... {int(player.overheat_timer)}s"
        drawText(overheat_text, font, surface, x, y + bar_height + 5, (255, 0, 0))


def teleport(player, proxy):
    player.rect.topleft = proxy.rect.topleft


def load_sliced_sprites(w, h, filename):
    """
    Specs :
        Master can be any width
        Sprites frames height must be the same height
        Master height must be len(frames)*frame.height
    """
    images = []
    master_image = pygame.image.load(os.path.join("data", filename)).convert_alpha()

    master_width, master_height = master_image.get_size()
    # for i in xrange(int(master_width/w)):
    for i in range(int(master_height / h)):
        # for i in xrange(int(master_height/h)):
        images.append(master_image.subsurface((0, i * h, w, h)))
        # images.append(master_image.subsurface((i*w,0,w,h)))
    return images


def muteUnMuteMusic():
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
    else:
        pygame.mixer.music.play()


# set up pygame, the window, and the mouse cursor
windowSurface = pygame.display.set_mode((WINDOWWIDTH, WINDOWHEIGHT))
iconImage = pygame.image.load("data/pygame_icon.bmp").convert()
icon = pygame.transform.scale(iconImage, (32, 32))
pygame.display.set_icon(icon)
pygame.display.set_caption("JShooter")
pygame.mouse.set_visible(False)
mainClock = pygame.time.Clock()
# set up font
pygame.font.init()
font = pygame.font.Font("data/freesansbold.ttf", 32)

# set up sounds
gameOverSound = loader.load_sound("gameover.wav")
# TODO build some sort of music handling queue / control object.
pygame.mixer.music.load("./data/theme.ogg")
# pygame.mixer.music.load('data/background.mid')

# set up images
player = player.Player()
proxy = proxy.Proxy()
baddieImage, baddieRect = loader.load_png("baddie.png")
bulletImage, bulletRect = loader.load_png("bullet.png")
powerupImage, powerupRect = loader.load_png("powerup.png")

# show the "Start" screen
drawText("JShooter", font, windowSurface, (WINDOWWIDTH / 10), (WINDOWHEIGHT / 10))
drawText(
    "Mouse Move", font, windowSurface, (WINDOWWIDTH / 10), (WINDOWHEIGHT / 10) + 50
)
drawText(
    "Mouse Button1 Shoots",
    font,
    windowSurface,
    (WINDOWWIDTH / 10),
    (WINDOWHEIGHT / 10) + 100,
)
drawText(
    "WASD Moves Proxy",
    font,
    windowSurface,
    (WINDOWWIDTH / 10),
    (WINDOWHEIGHT / 10) + 150,
)
drawText(
    "Spacebar Proxy BOMB",
    font,
    windowSurface,
    (WINDOWWIDTH / 10),
    (WINDOWHEIGHT / 10) + 200,
)
drawText(
    "TAB Teleport", font, windowSurface, (WINDOWWIDTH / 10), (WINDOWHEIGHT / 10) + 250
)
drawText(
    "[ & ] Adjust Music Volume",
    font,
    windowSurface,
    (WINDOWWIDTH / 10),
    (WINDOWHEIGHT / 10) + 300,
)
drawText(
    "m mutes the Music",
    font,
    windowSurface,
    (WINDOWWIDTH / 10),
    (WINDOWHEIGHT / 10) + 350,
)
drawText(
    "Pause: p, Q or ESC Quits",
    font,
    windowSurface,
    (WINDOWWIDTH / 10),
    (WINDOWHEIGHT / 10) + 400,
)
drawText(
    "Press a key to start.",
    font,
    windowSurface,
    (WINDOWWIDTH / 3) - 30,
    (WINDOWHEIGHT / 3) + 450,
)
pygame.display.update()
waitForPlayerToPressKey()

backgrounds = []
parallax_1 = load_sliced_sprites(1024, 1900, "parallax1-1024x1900.png")
parallax_2 = load_sliced_sprites(1024, 768, "parallax5-1024x768.png")
parallax_3 = load_sliced_sprites(1024, 768, "parallax2-1024x768.png")
parallax_4 = load_sliced_sprites(1024, 768, "parallax3-1024x768.png")
parallax_5 = load_sliced_sprites(1024, 768, "parallax4-1024x768.png")

prlx1 = parallax.Parallax(parallax_1, 60)
prlx1.speed = 10.0
prlx1.location = (0, 0)
prlx1.destination = Vector2(*(0, parallax_1[0].get_rect().h))
# prlx1.destination = Vector2(*(-parallax_1[0].get_rect().w, 0))
backgrounds.append(prlx1)

prlx2 = parallax.Parallax(parallax_2, 60)
prlx2.speed = 40.0
prlx2.location = (0, 0)
# prlx2.location = (0, 110)
prlx2.destination = Vector2(*(0, parallax_2[0].get_rect().h))
# prlx2.destination = Vector2(*(-parallax_2[0].get_rect().w, 110))
backgrounds.append(prlx2)

prlx3 = parallax.Parallax(parallax_3, 60)
prlx3.speed = 80.0
prlx3.location = (0, 0)
# prlx3.location = (0, 60)
prlx3.destination = Vector2(*(0, parallax_3[0].get_rect().h))
# prlx3.destination = Vector2(*(-parallax_3[0].get_rect().w, 60))
backgrounds.append(prlx3)

prlx4 = parallax.Parallax(parallax_4, 60)
prlx4.speed = 120.0
prlx4.location = (0, 0)
# prlx4.location = (0, 90)
prlx4.destination = Vector2(*(0, parallax_4[0].get_rect().h))
# prlx4.destination = Vector2(*(-parallax_4[0].get_rect().w, 90))
backgrounds.append(prlx4)

prlx5 = parallax.Parallax(parallax_5, 60)
prlx5.speed = 900.0
prlx5.location = (0, 0)
prlx5.destination = Vector2(*(0, parallax_5[0].get_rect().h))
# prlx5.destination = Vector2(*(-parallax_5[0].get_rect().w, 0))
backgrounds.append(prlx5)

bombs = 1
topScore = 0
while True:
    # set up the start of the game
    baddies = []
    bullets = []
    powerups = []
    proxyExplosions = []
    proxyExplosionCounter = 0
    score = 0
    # Reset player attributes for new game
    player.rect.topleft = (WINDOWWIDTH / 2, WINDOWHEIGHT - 50)
    player.heat = 0
    player.is_overheated = False
    player.overheat_timer = 0
    player.active_skill = None  # Reset skill for new game
    proxy.rect.topleft = (WINDOWWIDTH / 2, WINDOWHEIGHT - 75)
    reverseCheat = slowCheat = False
    baddieAddCounter = 0
    bulletAddCounter = 0
    powerupAddCounter = 0
    pygame.mixer.music.set_volume(float("0.5"))
    pygame.mixer.music.play(-1, 0.0)

    while True:  # the game loop runs while the game part is playing
        # score += 1 # increase score

        for event in pygame.event.get():
            if event.type == QUIT:
                terminate()

            if event.type == KEYDOWN:
                if event.key == K_TAB:
                    showSkillSelection(player)
                # moving the proxy
                if event.key == K_LEFT or event.key == ord("a"):
                    proxy.moveRight = False
                    proxy.moveLeft = True
                if event.key == K_RIGHT or event.key == ord("d"):
                    proxy.moveLeft = False
                    proxy.moveRight = True
                if event.key == K_UP or event.key == ord("w"):
                    proxy.moveDown = False
                    proxy.moveUp = True
                if event.key == K_DOWN or event.key == ord("s"):
                    proxy.moveUp = False
                    proxy.moveDown = True
                if event.key == K_SPACE:
                    if bombs > 0:
                        bombs -= 1
                        proxy.isExploding = True
                    # proxy.isShooting = True
                if event.key == ord("p"):
                    drawText(
                        "Game Paused",
                        font,
                        windowSurface,
                        (WINDOWWIDTH / 2),
                        (WINDOWHEIGHT / 2),
                    )
                    pygame.mixer.music.pause()
                    pygame.display.update()
                    
                    # Pause the game and get the duration
                    pause_duration = pauseGame()
                    
                    # Adjust heat and timers to account for paused time
                    if not player.is_overheated:
                        # Heat should not decrease during pause
                        pass  # Do nothing, heat remains the same
                    else:
                        # Overheat timer should not decrease during pause
                        player.overheat_timer += pause_duration
                        
                    pygame.mixer.music.unpause()
                if event.key == K_LEFTBRACKET:
                    vol = pygame.mixer.music.get_volume()
                    if vol > float("0.0"):
                        newVol = float(vol) - float("0.1")
                        pygame.mixer.music.set_volume(newVol)
                        # print "Volume Lowering" + str(newVol)
                if event.key == K_RIGHTBRACKET:
                    vol = pygame.mixer.music.get_volume()
                    if vol < float("1.0"):
                        newVol = float(vol) + float("0.1")
                        pygame.mixer.music.set_volume(newVol)
                        # print "Volume Upening" + str(newVol)

                # cheats
                if event.key == ord("z"):
                    reverseCheat = True
                if event.key == ord("x"):
                    slowCheat = True

            if event.type == KEYUP:
                if event.key == ord("z"):
                    reverseCheat = False
                    score = 0
                if event.key == ord("x"):
                    slowCheat = False
                    score = 0
                if event.key == K_LEFT or event.key == ord("a"):
                    proxy.moveLeft = False
                if event.key == K_RIGHT or event.key == ord("d"):
                    proxy.moveRight = False
                if event.key == K_UP or event.key == ord("w"):
                    proxy.moveUp = False
                if event.key == K_DOWN or event.key == ord("s"):
                    proxy.moveDown = False
                # if event.key == K_SPACE:
                if event.key == ord("m"):
                    muteUnMuteMusic()

                if event.key == K_ESCAPE or event.key == ord("q"):
                    terminate()

            if event.type == MOUSEMOTION:
                # If the mouse moves, move the player where the cursor is.
                player.rect.move_ip(
                    event.pos[0] - player.rect.centerx,
                    event.pos[1] - player.rect.centery,
                )

            if event.type == MOUSEBUTTONDOWN:
                player.isShooting = True

            if event.type == MOUSEBUTTONUP:
                player.isShooting = False

        # Add new baddies at the top of the screen, if needed.
        if not reverseCheat and not slowCheat:
            baddieAddCounter += 1
        if baddieAddCounter == ADDNEWBADDIERATE:
            baddieAddCounter = 0
            baddieSize = random.randint(BADDIEMINSIZE, BADDIEMAXSIZE)

            newBaddie = baddie.Baddie(
                baddieImage,
                (
                    pygame.Rect(
                        random.randint(0, WINDOWWIDTH - baddieSize),
                        0 - baddieSize,
                        baddieSize,
                        baddieSize,
                    )
                ),
                baddieSize,
                random.randint(BADDIEMINSPEED, BADDIEMAXSPEED),
                pygame.transform.scale(baddieImage, (baddieSize, baddieSize)),
            )

            baddies.append(newBaddie)

        # add new powerup
        powerupAddCounter += 1
        if powerupAddCounter == POWERUPRATE:
            powerupSize = 25
            powerupAddCounter = 0
            newPowerup = powerup.Powerup(
                powerupImage,
                (
                    pygame.Rect(
                        random.randint(0, WINDOWWIDTH - powerupSize),
                        0 - powerupSize,
                        powerupSize,
                        powerupSize,
                    )
                ),
                powerupSize,
                random.randint(BADDIEMINSPEED, BADDIEMAXSPEED),
                pygame.transform.scale(powerupImage, (powerupSize, powerupSize)),
                POWERUPTYPES[random.randint(0, len(POWERUPTYPES) - 1)],
            )
            powerups.append(newPowerup)

        # Move the mouse cursor to match the player.
        pygame.mouse.set_pos(player.rect.centerx, player.rect.centery)

        # Move the baddies down.
        for b in baddies:
            if not reverseCheat and not slowCheat:
                b.rect.move_ip(0, b.speed)
            elif reverseCheat:
                b.rect.move_ip(0, -5)
            elif slowCheat:
                b.rect.move_ip(0, 1)

        # Delete baddies that have fallen past the bottom.
        for b in baddies[:]:
            if b.rect.top > WINDOWHEIGHT:
                baddies.remove(b)
        # powerups
        for p in powerups:
            if not reverseCheat and not slowCheat:
                p.rect.move_ip(0, p.speed)
            elif reverseCheat:
                p.rect.move_ip(0, -5)
            elif slowCheat:
                p.rect.move_ip(0, 1)

        for p in powerups[:]:
            if p.rect.top > WINDOWHEIGHT:
                powerups.remove(p)

        if proxy.isExploding:
            if proxyExplosionCounter == 0:
                proxyExplosionCounter += 1
                newProxyExplosion = proxyexplosion.ProxyExplosion()
                newProxyExplosion.rect.x = proxy.rect.x - 75
                newProxyExplosion.rect.y = proxy.rect.y - 75
                proxyExplosions.append(newProxyExplosion)

        # Heat management
        if not player.is_overheated:
            # Normal cooldown when not overheated
            if player.heat > 0:
                player.heat -= player.heat_cooldown_rate * time_passed_seconds
                if player.heat < 0:
                    player.heat = 0
        else:
            # Overheat cooldown
            player.overheat_timer -= time_passed_seconds
            if player.overheat_timer <= 0:
                player.is_overheated = False
                player.heat = 0
                player.overheat_timer = 0
        
        # bullets from player
        if player.isShooting and not player.is_overheated:
            bulletAddCounter += 1
            if bulletAddCounter == SHOTTHROTTLE:
                bulletAddCounter = 0
                newBullet = bullet.Bullet(
                    bulletImage,
                    (
                        pygame.Rect(
                            player.rect.centerx,
                            player.rect.centery,
                            bulletSize,
                            bulletSize,
                        )
                    ),
                    BULLETSPEED,
                    pygame.transform.scale(bulletImage, (bulletSize, bulletSize)),
                    player.rect.centerx,
                    player.rect.centery,
                    "player",
                )
                # Add skill information to bullet
                newBullet.skill = player.active_skill
                bullets.append(newBullet)
                
                # Increase heat
                player.heat += player.heat_increase_per_shot
                if player.heat >= player.max_heat:
                    player.heat = player.max_heat
                    player.is_overheated = True
                    player.overheat_timer = player.overheat_cooldown_time
                
                # 只在玩家类型为"ricochet"时创建多个子弹，技能选择不影响子弹数量
        if player.type == "ricochet":
            # Create a second bullet for ricochet type
            newBullet2 = bullet.Bullet(
                bulletImage,
                (
                    pygame.Rect(
                        player.rect.centerx,
                        player.rect.centery,
                        bulletSize,
                        bulletSize,
                    )
                ),
                BULLETSPEED,
                pygame.transform.scale(bulletImage, (bulletSize, bulletSize)),
                player.rect.centerx,
                player.rect.centery,
                "player",
            )
            newBullet2.skill = player.active_skill
            bullets.append(newBullet2)

        # 初始化子弹移动相关变量
        temp = 0
        wave = -10
        direction = "right"
        # Move the bullets up.
        for bu in bullets:
            if not reverseCheat and not slowCheat:
                # 根据子弹技能调整移动速度
                bullet_speed = bu.speed
                if bu.skill == "slow":
                    bullet_speed = bu.speed * 0.5  # 减速子弹自身减速
                
                if player.type == "normal" and bu.owner == "player":
                    bu.rect.move_ip(0, -bullet_speed)
                elif player.type == "random" and bu.owner == "player":
                    bu.rect.move_ip(random.randint(-10, 10), -bullet_speed)
                elif player.type == "wave" and bu.owner == "player":
                    if wave == 10 and direction == "right":
                        direction = "left"
                        wave -= 1
                    elif wave == -10 and direction == "left":
                        direction = "right"
                        wave += 1
                    elif direction == "left":
                        bu.rect.move_ip(wave, -bullet_speed)
                        wave -= 1
                    elif direction == "right":
                        bu.rect.move_ip(wave, -bullet_speed)
                        wave += 1

                elif player.type == "ricochet" and bu.owner == "player":
                    if temp == 0:
                        bu.rect.move_ip(-5, -bullet_speed)
                        temp += 1
                    elif temp == 1:
                        bu.rect.move_ip(0, -bullet_speed)
                        temp += 1
                    else:
                        bu.rect.move_ip(5, -bullet_speed)
                        temp = 0
            elif reverseCheat:
                bu.rect.move_ip(0, -5)
            elif slowCheat:
                bu.rect.move_ip(0, 1)

        # Delete bullets that have moved past the top of the screen
        for bu in bullets[:]:
            if bu.rect.top > WINDOWHEIGHT:
                bullets.remove(bu)

        # Move the proxy around
        if proxy.moveDown and proxy.rect.bottom < WINDOWHEIGHT:
            proxy.rect.top += proxy.speed
        if proxy.moveUp and proxy.rect.top > 0:
            proxy.rect.top -= proxy.speed
        if proxy.moveLeft and proxy.rect.left > 0:
            proxy.rect.left -= proxy.speed
        if proxy.moveRight and proxy.rect.right < WINDOWWIDTH:
            proxy.rect.right += proxy.speed

        # Draw the game world on the window.
        #        windowSurface.fill(BACKGROUNDCOLOR)
        windowSurface.blit(background, (0, 0))
        time_passed = mainClock.tick(60)
        time_passed_seconds = time_passed / 1000.0

        for parallax in backgrounds:
            parallax.process(time_passed_seconds)
            parallax.render(windowSurface)

        # Draw the heat bar
        drawHeatBar(player, windowSurface)
        
        # Draw the score and top score.
        drawText("Score: %s" % (score), font, windowSurface, 10, 50)
        drawText("Top Score: %s" % (topScore), font, windowSurface, 10, 90)
        drawText("Bombs left: %s" % (bombs), font, windowSurface, 10, 130)
        
        # Draw active skill
        if player.active_skill:
            skill_names = {
                "penetrating": "穿透子弹",
                "slow": "减速子弹",
                "explosive": "爆炸弹"
            }
            drawText(f"Active Skill: {skill_names[player.active_skill]}", font, windowSurface, 10, 170)

        # Draw the player's rectangle
        windowSurface.blit(proxy.image, proxy.rect)
        windowSurface.blit(player.image, player.rect)
        for pe in proxyExplosions:
            if pe.frame < pe.frame_limit:
                pe.frame += pe.frame_step
                # print "Frame " + str(pe.frame)
                pe.image = pygame.transform.scale(pe.image, (pe.frame, pe.frame))
                windowSurface.blit(pe.image, pe.rect)
                # pe.rect.inflate(10,10)
            else:
                proxy.isExploding = False
                proxyExplosionCounter = 0
                proxyExplosions.remove(pe)
        # Draw each baddie
        for b in baddies:
            windowSurface.blit(b.surface, b.rect)

        # draw the bullets
        for bu in bullets:
            windowSurface.blit(bu.surface, bu.rect)

        # powerups
        for p in powerups:
            windowSurface.blit(p.surface, p.rect)

        pygame.display.update()

        # check if the bullets have hit the baddies
        for bu in bullets[:]:
            # 爆炸子弹需要特殊处理，因为它会影响多个敌人
            if bu.skill == "explosive":
                # 检查是否有任何敌人被击中
                hit_enemies = []
                for b in baddies[:]:
                    if bulletHasHitBaddie(bu, b):
                        hit_enemies.append(b)
                
                # 如果有敌人被击中，应用爆炸效果
                if hit_enemies:
                    score, remove_bullet = applyBulletSkill(bu, hit_enemies[0], baddies, bullets, score, time_passed_seconds)
                    if remove_bullet and bu in bullets:
                        bullets.remove(bu)
            else:
                # 普通子弹处理
                for b in baddies[:]:
                    if bulletHasHitBaddie(bu, b):
                        score, remove_bullet = applyBulletSkill(bu, b, baddies, bullets, score, time_passed_seconds)
                        if remove_bullet and bu in bullets:
                            bullets.remove(bu)
                        break
        
        # Update slow timers for baddies
        for b in baddies:
            if hasattr(b, 'slow_timer') and b.slow_timer > 0:
                b.slow_timer -= time_passed_seconds
                if b.slow_timer <= 0:
                    b.speed = getattr(b, 'original_speed', b.speed)
                    del b.slow_timer
                    if hasattr(b, 'original_speed'):
                        del b.original_speed

        if proxy.isExploding == True:
            for b in baddies[:]:
                if proxyExplosionHitBaddie(pe, b):
                    baddies.remove(b)

        # Check if any of the baddies have hit the player.
        if playerHasHitBaddie(player.rect, baddies):
            if score > topScore:
                topScore = score  # set new top score
            break

        # powerup
        for p in powerups[:]:
            if playerHasHitPowerup(player, p):
                player.type = p.type
                # print "Setting the players bullets to " + p.type
                powerups.remove(p)
                # When switching weapon type, heat is not reset
            elif proxyHasHitPowerup(proxy, p):
                bombs += 1
                powerups.remove(p)

        mainClock.tick(FPS)

    # Stop the game and show the "Game Over" screen.
    pygame.mixer.music.stop()
    gameOverSound.play()

    drawText("GAME OVER", font, windowSurface, (WINDOWWIDTH / 3), (WINDOWHEIGHT / 3))
    drawText(
        "Press a key to play again.",
        font,
        windowSurface,
        (WINDOWWIDTH / 3) - 80,
        (WINDOWHEIGHT / 3) + 50,
    )
    pygame.display.update()
    waitForPlayerToPressKey()

    gameOverSound.stop()
