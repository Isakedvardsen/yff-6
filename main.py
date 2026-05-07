import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 1100, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# ================= COLORS =================
BLACK=(20,20,20)
RED=(220,60,60)
BLUE=(70,130,255)
GREEN=(60,200,80)
YELLOW=(255,220,0)
ORANGE=(255,140,0)

# ================= SCREEN SHAKE =================
shake = 0
def add_shake():
    global shake
    shake = 10

# ================= PLAYER =================
player = pygame.Rect(500, 350, 40, 40)

hp = 120
max_hp = 120
xp = 0
level = 1
coins = 0

stamina = 100
max_stamina = 100

weapon = "sword"
weapons = {
    "sword":10,
    "axe":15,
    "bow":8
}

# ================= WORLD =================
areas = ["Village","Forest","Cave","Desert"]
area_i = 0
area = areas[area_i]

def switch_area():
    global area_i, area
    area_i = (area_i+1)%len(areas)
    area = areas[area_i]

# ================= ENEMIES =================
enemies = []

def spawn_enemy():
    enemies.append({
        "rect":pygame.Rect(random.randint(100,1000),random.randint(100,700),35,35),
        "hp":40,
        "speed":2,
        "fear":False
    })

for _ in range(8):
    spawn_enemy()

# ================= PROJECTILES =================
arrows = []

def shoot():
    arrows.append(pygame.Rect(player.x, player.y, 10,5))

# ================= LOOT =================
loot = []

def drop(x,y):
    r=random.random()
    if r<0.6:
        loot.append((pygame.Rect(x,y,10,10),"coin"))
    elif r<0.85:
        loot.append((pygame.Rect(x,y,12,12),"heal"))
    else:
        loot.append((pygame.Rect(x,y,12,12),"power"))

# ================= BOSS =================
boss = {"rect":pygame.Rect(850,350,140,140),"hp":250,"phase":0}

# ================= QUEST =================
kills = 0
quest = 10

# ================= LOOP =================
running=True
while running:
    clock.tick(60)

    screen.fill((60,160,60) if area=="Village" else (40,120,60))

    # shake offset
    ox = random.randint(-shake,shake) if shake else 0
    oy = random.randint(-shake,shake) if shake else 0
    shake = max(0, shake-1)

    for e in pygame.event.get():
        if e.type==pygame.QUIT:
            running=False

    keys = pygame.key.get_pressed()

    # ================= SWITCH WEAPON =================
    if keys[pygame.K_1]: weapon="sword"
    if keys[pygame.K_2]: weapon="axe"
    if keys[pygame.K_3]: weapon="bow"

    # ================= MOVE =================
    spd = 5
    if keys[pygame.K_LSHIFT] and stamina>0:
        spd = 8
        stamina -= 0.5
    else:
        stamina = min(max_stamina, stamina+0.2)

    if keys[pygame.K_w]: player.y-=spd
    if keys[pygame.K_s]: player.y+=spd
    if keys[pygame.K_a]: player.x-=spd
    if keys[pygame.K_d]: player.x+=spd

    player.x=max(0,min(WIDTH-40,player.x))
    player.y=max(0,min(HEIGHT-40,player.y))

    # ================= AREA SWITCH =================
    if player.x>1050:
        switch_area()
        player.x=50

    # ================= ATTACK =================
    attack = pygame.Rect(player.x-60,player.y-60,120,120) if keys[pygame.K_SPACE] else None

    if keys[pygame.K_f] and weapon=="bow":
        shoot()

    # ================= ENEMIES =================
    for e in enemies[:]:

        dx=player.x-e["rect"].x
        dy=player.y-e["rect"].y
        d=max(1,math.sqrt(dx*dx+dy*dy))

        # fear system
        if e["hp"]<15:
            e["fear"]=True

        if e["fear"]:
            e["rect"].x -= int(dx/d*e["speed"])
            e["rect"].y -= int(dy/d*e["speed"])
        else:
            e["rect"].x += int(dx/d*e["speed"])
            e["rect"].y += int(dy/d*e["speed"])

        if e["rect"].colliderect(player):
            hp-=0.3
            add_shake()

        if attack and attack.colliderect(e["rect"]):
            e["hp"]-=weapons[weapon]
            add_shake()

        for a in arrows[:]:
            if a.colliderect(e["rect"]):
                e["hp"]-=12
                arrows.remove(a)

        if e["hp"]<=0:
            drop(e["rect"].x,e["rect"].y)
            enemies.remove(e)
            kills+=1
            xp+=10
            spawn_enemy()

    # ================= PROJECTILES =================
    for a in arrows:
        a.x += 10
        if a.x>WIDTH:
            arrows.remove(a)

    # ================= BOSS =================
    if kills>10:

        dx=player.x-boss["rect"].x
        dy=player.y-boss["rect"].y
        d=max(1,math.sqrt(dx*dx+dy*dy))

        boss["rect"].x+=int(dx/d*2)
        boss["rect"].y+=int(dy/d*2)

        if attack and attack.colliderect(boss["rect"]):
            boss["hp"]-=weapons[weapon]*1.5
            add_shake()

        if boss["hp"]<=0:
            coins+=20
            boss["hp"]=9999  # dead state

    # ================= LOOT =================
    for l in loot[:]:
        r,t=l
        if player.colliderect(r):
            if t=="coin": coins+=1
            if t=="heal": hp=min(max_hp,hp+20)
            if t=="power": weapons[weapon]+=1
            loot.remove(l)

    # ================= LEVEL =================
    if xp>=level*50:
        level+=1
        xp=0
        max_hp+=10
        hp=max_hp

    # ================= DRAW =================
    screen.blit(pygame.Surface((WIDTH,HEIGHT)),(ox,oy))

    pygame.draw.rect(screen,BLUE,player.move(ox,oy))

    for e in enemies:
        pygame.draw.rect(screen,RED,e["rect"].move(ox,oy))

    for l in loot:
        r,t=l
        c=YELLOW if t=="coin" else GREEN if t=="heal" else ORANGE
        pygame.draw.rect(screen,c,r.move(ox,oy))

    for a in arrows:
        pygame.draw.rect(screen,YELLOW,a.move(ox,oy))

    if kills>10:
        pygame.draw.rect(screen,ORANGE,boss["rect"].move(ox,oy))

    if attack:
        pygame.draw.circle(screen,YELLOW,player.center,60,2)

    # ================= UI =================
    font=pygame.font.SysFont("arial",20)

    pygame.draw.rect(screen,GREEN,(20,20,int(200*(hp/max_hp)),20))

    screen.blit(font.render(f"HP {hp}",True,BLACK),(20,50))
    screen.blit(font.render(f"Level {level}",True,BLACK),(20,75))
    screen.blit(font.render(f"Kills {kills}",True,BLACK),(20,100))
    screen.blit(font.render(f"Coins {coins}",True,BLACK),(20,125))
    screen.blit(font.render(f"Weapon {weapon}",True,BLACK),(20,150))

    pygame.display.flip()

pygame.quit()

