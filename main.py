import pygame, sys

pygame.init()
pygame.mixer.init()

TILE = 64
WIDTH, HEIGHT = 960, 640
SPEED = 4
VIS_RADIUS = 2
TRAP_DELAY = 35

screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
pygame.display.set_caption("Labyrinth")

player_frames = [pygame.transform.scale(pygame.image.load(f"assets/player_{i}.png"), (TILE, TILE)) for i in range(1, 5)]
trap_frames = [pygame.transform.scale(pygame.image.load(f"assets/trap_{i}.png"), (TILE, TILE)) for i in range(1, 5)]
wall_img = pygame.transform.scale(pygame.image.load("assets/wall.png"), (TILE, TILE))
floor_img = pygame.transform.scale(pygame.image.load("assets/floor.png"), (TILE, TILE))
key_img = pygame.transform.scale(pygame.image.load("assets/key.png"), (TILE, TILE))
exit_img = pygame.transform.scale(pygame.image.load("assets/exit.png"), (TILE, TILE))

s_step = pygame.mixer.Sound("assets/sounds/step.wav")
s_key = pygame.mixer.Sound("assets/sounds/key.wav")
s_exit = pygame.mixer.Sound("assets/sounds/exit.wav")
s_death = pygame.mixer.Sound("assets/sounds/death.wav")
s_trap = pygame.mixer.Sound("assets/sounds/trap.wav")

pygame.mixer.music.load("assets/sounds/menu_music.wav")
pygame.mixer.music.play(-1)

levels = [

[
"#####################",
"#P      #        E  #",
"# ####### ####### ###",
"#     T      K      #",
"### ###     ### #####",
"#         T         #",
"#####################"
],

[
"#########################",
"#P      #      T        #",
"# ####### ########### ####",
"#     T    #   K       E #",
"##### ### ### ### #######",
"#         #     T       #",
"#########################"
],

[
"############################",
"#P       T    #######     #",
"###### ####        K   T  #",
"#      #    ####### #######",
"#  T       #       #      #",
"########## #   E   ########",
"#          #              #",
"############################"
]

]

current_level = 0
level = levels[current_level]

walls = []
traps = []
player = None
key_pos = None
exit_pos = None
has_key = False
lives = 3

font_big = pygame.font.SysFont("pastone", 72)
font_mid = pygame.font.SysFont("pastone", 32)

def game_over_screen():
    global lives, current_level
    pygame.mixer.music.stop()
    s_death.play()

    while True:
        screen.fill((0,0,0))
        t = font_big.render("GAME OVER", True, (255,80,80))
        press = font_mid.render("Press ENTER to return to menu", True, (200,200,200))
        screen.blit(t, (WIDTH//2 - t.get_width()//2, 200))
        screen.blit(press, (WIDTH//2 - press.get_width()//2, 330))
        pygame.display.update()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
                lives = 3
                current_level = 0
                pygame.mixer.music.load("assets/sounds/menu_music.wav")
                pygame.mixer.music.play(-1)
                menu()
                pygame.mixer.music.load("assets/sounds/bg_music.wav")
                pygame.mixer.music.play(-1)
                load_level()
                return


def load_level():
    global player, has_key, walls, traps, key_pos, exit_pos, level
    walls, traps = [], []
    has_key = False
    for y, row in enumerate(level):
        for x, tile in enumerate(row):
            px, py = x*TILE, y*TILE
            if tile == "#": walls.append(pygame.Rect(px, py, TILE, TILE))
            if tile == "T": traps.append(pygame.Rect(px, py, TILE, TILE))
            if tile == "P": player = pygame.Rect(px, py, TILE, TILE)
            if tile == "K": key_pos = (px, py)
            if tile == "E": exit_pos = (px, py)

def cam():
    return player.centerx - WIDTH//2, player.centery - HEIGHT//2

def visible_cells():
    gx, gy = player.x // TILE, player.y // TILE
    vis = set()
    for y in range(len(level)):
        for x in range(len(level[0])):
            dist = abs(x - gx) + abs(y - gy)
            if dist > VIS_RADIUS:
                continue
            if level[y][x] == "#":
                vis.add((x, y))
                continue
            cx, cy = gx, gy
            blocked = False
            step_x = 1 if x > gx else -1
            for _ in range(abs(x - gx)):
                cx += step_x
                if level[cy][cx] == "#":
                    blocked = True
                    break
            if not blocked:
                step_y = 1 if y > gy else -1
                for _ in range(abs(y - gy)):
                    cy += step_y
                    if level[cy][cx] == "#":
                        blocked = True
                        break
            if not blocked:
                vis.add((x, y))
    return vis

def menu():
    font = pygame.font.SysFont("pastone", 60)
    small = pygame.font.SysFont("pastone", 28)
    sel = 0
    buttons = ["NEW GAME", "EXIT"]
    while True:
        screen.fill((15,15,30))
        t = font.render("Labyrinth", True, (200,200,255))
        screen.blit(t, (WIDTH//2 - t.get_width()//2, 150))
        for i,b in enumerate(buttons):
            c = (255,200,120) if sel==i else (180,180,180)
            r = small.render(b, True, c)
            screen.blit(r, (WIDTH//2 - r.get_width()//2, 300 + i*50))
        pygame.display.update()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_w: sel = (sel-1)%2
                if e.key == pygame.K_s: sel = (sel+1)%2
                if e.key == pygame.K_RETURN:
                    if sel == 0: return
                    if sel == 1: sys.exit()

menu()
pygame.mixer.music.load("assets/sounds/bg_music.wav")
pygame.mixer.music.play(-1)

load_level()
anim = 0
trap_anim = 0
trap_timer = 0
step_timer = 0

while True:
    dt = clock.tick(60)
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            sys.exit()

    if lives <= 0:
        game_over_screen()

    keys = pygame.key.get_pressed()
    dx = dy = 0
    if keys[pygame.K_w]: dy = -SPEED
    if keys[pygame.K_s]: dy = SPEED
    if keys[pygame.K_a]: dx = -SPEED
    if keys[pygame.K_d]: dx = SPEED

    nr = player.move(dx,0)
    if all(not nr.colliderect(w) for w in walls): player = nr
    nr = player.move(0,dy)
    if all(not nr.colliderect(w) for w in walls): player = nr

    if dx or dy:
        step_timer += 1
        if step_timer > 12:
            s_step.play()
            step_timer = 0

    anim = (anim+1)%4

    trap_timer += 1
    if trap_timer > TRAP_DELAY:
        trap_anim = (trap_anim+1)%4
        trap_timer = 0
        if trap_anim == 2:
            s_trap.play()

    if trap_anim >= 2:
        for t in traps:
            if player.colliderect(t):
                s_death.play()
                lives -= 1
                load_level()
                break

    if player.topleft == key_pos and not has_key:
        has_key = True
        s_key.play()

    if has_key and player.topleft == exit_pos:
        s_exit.play()
        current_level += 1
        if current_level >= len(levels):
            current_level = 0
        level = levels[current_level]
        load_level()

    screen.fill((0,0,0))
    cx, cy = cam()
    vis = visible_cells()

    for y,row in enumerate(level):
        for x,tile in enumerate(row):
            if (x,y) in vis:
                px,py = x*TILE-cx, y*TILE-cy
                screen.blit(floor_img,(px,py))
                if tile=="#": screen.blit(wall_img,(px,py))
                if tile=="T":
                    screen.blit(trap_frames[trap_anim],(px,py))

    kx,ky = key_pos[0]//TILE, key_pos[1]//TILE
    if not has_key and (kx,ky) in vis:
        screen.blit(key_img,(key_pos[0]-cx,key_pos[1]-cy))

    ex,ey = exit_pos[0]//TILE, exit_pos[1]//TILE
    if (ex,ey) in vis:
        screen.blit(exit_img,(exit_pos[0]-cx,exit_pos[1]-cy))

    screen.blit(player_frames[anim], (player.x-cx, player.y-cy))

    lives_text = font_mid.render(f"Lives: {lives}", True, (255,200,200))
    screen.blit(lives_text, (15, 10))

    pygame.display.update()
