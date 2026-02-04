# 2.5D Pixel Maker - Pygame Zero (pgzero-web compatible)

WIDTH = 800
HEIGHT = 600

TILE = 32

# Level data
solids = set()      # (gx, gy)
coins = set()       # (gx, gy)
enemies = set()     # (gx, gy)

mode = "edit"       # "edit" or "play"
brush = "solid"     # "solid", "coin", "enemy"

# Player
player = {
    "x": 100.0,
    "y": 100.0,
    "vx": 0.0,
    "vy": 0.0,
    "w": TILE,
    "h": TILE,
    "ground": False
}

camera_x = 0.0
runtime_enemies = []


def grid_from_pos(pos):
    return int(pos[0] // TILE), int(pos[1] // TILE)


def rects_collide(ax, ay, aw, ah, bx, by, bw, bh):
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


def solid_rects():
    rects = []
    for gx, gy in solids:
        rects.append((gx * TILE, gy * TILE, TILE, TILE))
    return rects


def reset_player():
    player["x"] = 100
    player["y"] = 100
    player["vx"] = 0
    player["vy"] = 0
    player["ground"] = False


def build_runtime_enemies():
    runtime_enemies[:] = []
    for gx, gy in enemies:
        runtime_enemies.append({
            "x": gx * TILE,
            "y": gy * TILE,
            "w": TILE,
            "h": TILE,
            "vx": 1.8
        })


def switch_to_play():
    global mode
    mode = "play"
    reset_player()
    build_runtime_enemies()


def switch_to_edit():
    global mode
    mode = "edit"


def update():
    if mode == "play":
        update_play()


def update_play():
    global camera_x

    # Horizontal input
    if keyboard.left:
        player["vx"] = -4
    elif keyboard.right:
        player["vx"] = 4
    else:
        player["vx"] = 0

    # Jump
    if keyboard.space and player["ground"]:
        player["vy"] = -11
        player["ground"] = False

    # Gravity
    player["vy"] += 0.6

    px = player["x"]
    py = player["y"]
    pw = player["w"]
    ph = player["h"]

    new_x = px + player["vx"]
    new_y = py + player["vy"]

    # Horizontal collision
    for sx, sy, sw, sh in solid_rects():
        if rects_collide(new_x, py, pw, ph, sx, sy, sw, sh):
            if player["vx"] > 0:
                new_x = sx - pw
            elif player["vx"] < 0:
                new_x = sx + sw
            player["vx"] = 0

    # Vertical collision
    player["ground"] = False
    for sx, sy, sw, sh in solid_rects():
        if rects_collide(px, new_y, pw, ph, sx, sy, sw, sh):
            if player["vy"] > 0:
                new_y = sy - ph
                player["ground"] = True
            elif player["vy"] < 0:
                new_y = sy + sh
            player["vy"] = 0

    player["x"] = new_x
    player["y"] = new_y

    # Camera
    camera_x = player["x"] - WIDTH // 2
    if camera_x < 0:
        camera_x = 0

    # Coin collection
    to_remove = []
    for gx, gy in coins:
        cx = gx * TILE
        cy = gy * TILE
        if rects_collide(player["x"], player["y"], pw, ph, cx, cy, TILE, TILE):
            to_remove.append((gx, gy))
    for c in to_remove:
        coins.remove(c)

    # Enemies
    for e in runtime_enemies:
        ex = e["x"] + e["vx"]
        ey = e["y"]
        ew = e["w"]
        eh = e["h"]

        hit = False
        for sx, sy, sw, sh in solid_rects():
            if rects_collide(ex, ey, ew, eh, sx, sy, sw, sh):
                hit = True
                break
        if hit:
            e["vx"] *= -1
            ex = e["x"] + e["vx"]

        e["x"] = ex

        # Player hit enemy → reset
        if rects_collide(player["x"], player["y"], pw, ph, e["x"], e["y"], ew, eh):
            reset_player()


def draw():
    screen.clear()
    if mode == "edit":
        draw_edit()
    else:
        draw_play()


# ---------- 2.5D STYLE HELPERS ----------

def draw_2_5d_block(x, y, w, h, base_color):
    # Chunky + smooth shading mix
    r, g, b = base_color

    # Top face
    top_color = (min(r + 25, 255), min(g + 25, 255), min(b + 25, 255))
    screen.draw.filled_rect(Rect((x, y), (w, h - 6)), top_color)

    # Front face
    front_color = (max(r - 15, 0), max(g - 15, 0), max(b - 15, 0))
    screen.draw.filled_rect(Rect((x, y + h - 6), (w, 6)), front_color)

    # Left edge
    edge_color = (max(r - 35, 0), max(g - 35, 0), max(b - 35, 0))
    screen.draw.filled_rect(Rect((x, y), (3, h)), edge_color)

    # Outline
    screen.draw.rect(Rect((x, y), (w, h)), (20, 20, 20))


def draw_2_5d_coin(x, y):
    # Coin body
    screen.draw.filled_rect(Rect((x + 8, y + 8), (TILE - 16, TILE - 16)), (240, 210, 60))
    # Inner shading
    screen.draw.filled_rect(Rect((x + 10, y + 10), (TILE - 20, TILE - 20)), (255, 230, 90))
    # Shine
    screen.draw.filled_rect(Rect((x + 12, y + 12), (6, 6)), (255, 255, 255))


def draw_2_5d_enemy(x, y):
    # Body
    draw_2_5d_block(x, y, TILE, TILE, (200, 70, 70))
    # Eyes
    screen.draw.filled_rect(Rect((x + 8, y + 10), (6, 8)), (20, 20, 20))
    screen.draw.filled_rect(Rect((x + TILE - 14, y + 10), (6, 8)), (20, 20, 20))


def draw_2_5d_player(x, y):
    # Body
    draw_2_5d_block(x, y, TILE, TILE, (70, 140, 230))
    # Face
    screen.draw.filled_rect(Rect((x + 8, y + 8), (TILE - 16, TILE - 18)), (200, 220, 255))
    # Eyes
    screen.draw.filled_rect(Rect((x + 11, y + 12), (4, 4)), (20, 20, 20))
    screen.draw.filled_rect(Rect((x + TILE - 15, y + 12), (4, 4)), (20, 20, 20))


def draw_parallax_background():
    # Simple layered background for 2.5D feel
    # Far layer
    screen.fill((40, 40, 60))
    for i in range(0, WIDTH, 120):
        screen.draw.filled_rect(Rect((i, 260), (80, 200)), (50, 50, 80))
    # Mid layer
    for i in range(-100, WIDTH + 100, 160):
        screen.draw.filled_rect(Rect((i, 320), (100, 200)), (60, 60, 90))


# ---------- DRAW MODES ----------

def draw_edit():
    draw_parallax_background()

    # Grid
    for x in range(0, WIDTH, TILE):
        screen.draw.line((x, 0), (x, HEIGHT), (60, 60, 80))
    for y in range(0, HEIGHT, TILE):
        screen.draw.line((0, y), (WIDTH, y), (60, 60, 80))

    # Solids
    for gx, gy in solids:
        x = gx * TILE
        y = gy * TILE
        draw_2_5d_block(x, y, TILE, TILE, (120, 120, 140))

    # Coins
    for gx, gy in coins:
        x = gx * TILE
        y = gy * TILE
        draw_2_5d_coin(x, y)

    # Enemies
    for gx, gy in enemies:
        x = gx * TILE
        y = gy * TILE
        draw_2_5d_enemy(x, y)

    screen.draw.text("EDIT MODE — 1:Solid  2:Coin  3:Enemy  ENTER:Play",
                     (10, 10), color="white")
    screen.draw.text("Brush: " + brush, (10, 30), color="white")


def draw_play():
    draw_parallax_background()

    # Solids
    for gx, gy in solids:
        x = gx * TILE - camera_x
        y = gy * TILE
        draw_2_5d_block(x, y, TILE, TILE, (120, 120, 140))

    # Coins
    for gx, gy in coins:
        x = gx * TILE - camera_x
        y = gy * TILE
        draw_2_5d_coin(x, y)

    # Enemies
    for e in runtime_enemies:
        x = e["x"] - camera_x
        y = e["y"]
        draw_2_5d_enemy(x, y)

    # Player
    px = player["x"] - camera_x
    py = player["y"]
    draw_2_5d_player(px, py)

    screen.draw.text("PLAY MODE — Arrows Move, Space Jump, R Edit",
                     (10, 10), color="white")


# ---------- INPUT ----------

def on_mouse_down(pos):
    global solids, coins, enemies

    if mode != "edit":
        return

    gx, gy = grid_from_pos(pos)

    if brush == "solid":
        if (gx, gy) in solids:
            solids.remove((gx, gy))
        else:
            solids.add((gx, gy))

    elif brush == "coin":
        if (gx, gy) in coins:
            coins.remove((gx, gy))
        else:
            coins.add((gx, gy))

    elif brush == "enemy":
        if (gx, gy) in enemies:
            enemies.remove((gx, gy))
        else:
            enemies.add((gx, gy))


def on_key_down(key):
    global brush

    if key == keys.ONE:
        brush = "solid"
    elif key == keys.TWO:
        brush = "coin"
        # keep brush
    elif key == keys.THREE:
        brush = "enemy"
    elif key == keys.RETURN:
        if mode == "edit":
            switch_to_play()
    elif key == keys.R:
        if mode == "play":
            switch_to_edit()
