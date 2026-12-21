"""Treasure Hunt 3D — a small, procedural island game using Ursina."""
from math import atan2, degrees, sin
from random import Random
from pathlib import Path
import sys

from ursina import (Ursina, Entity, Text, Button, Vec3, color, camera,
                    window, held_keys, time, application, Mesh, load_texture)
from level import (WIDTH, HEIGHT, WALLS, KEYS, TREASURES, GATES, GameState,
                   ROCK_TRACKS, ROCK_RADIUS, rock_position)

app = Ursina(editor_ui_enabled=False, development_mode=False)
window.title = "Treasure Hunt 3D"
window.borderless = False
window.color = color.rgb32(24, 49, 59)
camera.fov = 42

def tint(hex_value):
    return color.rgb32(*(int(hex_value[i:i+2], 16) for i in (0, 2, 4)))

SEA = tint("287e8a")
SAND = tint("d4ad72")
STONE = tint("907552")
CAP = tint("5d827c")
DARK = tint("314f50")
GOLD = tint("efbc51")
PALE = tint("f9dfa1")
WOOD = tint("855338")
LEAF = tint("628658")
INK = tint("142d35")
WHITE = tint("fff1d2")
MINT = tint("86d8bc")

world = Entity()
rng = Random(23)

def box(parent, pos, size, shade, **kwargs):
    return Entity(parent=parent, model="cube", position=pos, scale=size,
                  color=shade, **kwargs)

def grid_position(x, row, height=0):
    return Vec3(x - (WIDTH - 1) / 2, height, (HEIGHT - 1) / 2 - row)

# All texture files are generated locally and bundled with the project.
ASSETS = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "assets"
sand_texture = load_texture("sand.png", ASSETS)
brick_texture = load_texture("brick.png", ASSETS)
water_texture = load_texture("water.png", ASSETS)

# Merge stationary boxes by material to reduce draw calls.
def box_batch(items, shade, texture=None):
    vertices, triangles, uvs, colors = [], [], [], []
    faces = (
        ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
        ((1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)),
        ((0, 0, 1), (0, 1, 1), (0, 1, 0), (0, 0, 0)),
        ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
        ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
        ((0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 0, 1)),
    )
    for center, size in items:
        for face, brightness in zip(faces, (215, 195, 235, 180, 255, 155)):
            n = len(vertices)
            for corner in face:
                vertices.append(tuple(center[i] + (corner[i] - .5) * size[i] for i in range(3)))
            triangles.extend((n, n+1, n+2, n, n+2, n+3))
            uvs.extend(((0, 0), (0, 1), (1, 1), (1, 0)))
            colors.extend([color.rgb32(brightness, brightness, brightness)] * 4)
    if vertices:
        kwargs = dict(parent=world, model=Mesh(vertices=vertices, triangles=triangles,
                                               uvs=uvs, colors=colors), color=shade)
        if texture is not None:
            kwargs["texture"] = texture
        return Entity(**kwargs)

# Textured sea, layered sandstone shore and warm sand floor.
box(world, (0, -.93, 0), (65, .12, 55), color.white,
    texture=water_texture, texture_scale=(12, 10))
box(world, (0, -.65, 0), (WIDTH + 1.05, .40, HEIGHT + 1.05), DARK)
box(world, (0, -.39, 0), (WIDTH + .80, .24, HEIGHT + .80), STONE)
box(world, (0, -.21, 0), (WIDTH + .48, .13, HEIGHT + .48), PALE)
box(world, (0, -.08, 0), (WIDTH + .22, .16, HEIGHT + .22), color.white,
    texture=sand_texture, texture_scale=(5, 4))

wall_bodies, wall_bases, wall_caps, wall_inlays = [], [], [], []
for x, row in sorted(WALLS):
    p = grid_position(x, row)
    wall_bases.append((p + Vec3(0, .055, 0), (1.0, .11, 1.0)))
    wall_bodies.append((p + Vec3(0, .48, 0), (.96, .78, .96)))
    wall_caps.append((p + Vec3(0, .92, 0), (1.0, .16, 1.0)))
    if (x + row) % 4 == 0:
        wall_inlays.append((p + Vec3(0, 1.015, 0), (.64, .035, .64)))
box_batch(wall_bases, DARK)
box_batch(wall_bodies, color.white, brick_texture)
box_batch(wall_caps, CAP)
box_batch(wall_inlays, tint("83a59a"))

# Stylized palms on small offshore islets.
for x, z in ((-13, -4), (13, 3), (6, 10), (-5, 10)):
    box(world, (x, -.76, z), (1.8, .26, 1.55), SAND)
    for k in range(4):
        box(world, (x + k*.055, -.50 + k*.28, z), (.16, .32, .16), WOOD)
    crown = Entity(parent=world, position=(x+.17, .50, z))
    for angle in range(0, 360, 60):
        leaf = Entity(parent=crown, rotation_y=angle)
        box(leaf, (0, -.03, .39), (.26, .10, .78), LEAF, rotation_x=12)
        box(leaf, (0, -.13, .72), (.17, .08, .30), tint("83a363"), rotation_x=22)

# Small path plants stay off the marked rock tracks and collectible tiles.
reserved = set(KEYS) | set(TREASURES) | set(GATES) | {(2, 12)}
for left, right, row, _, _ in ROCK_TRACKS:
    reserved.update((x, row) for x in range(int(left)-1, int(right)+2))
for x in range(1, WIDTH - 1):
    for row in range(1, HEIGHT - 1):
        if (x, row) not in WALLS and (x, row) not in reserved and rng.random() < .045:
            p = grid_position(x + .27, row - .27)
            for angle in (0, 120, 240):
                leaf = Entity(parent=world, position=p, rotation_y=angle)
                box(leaf, (0, .12, .06), (.08, .27, .09), LEAF, rotation_x=25)

# Painted warning lanes and moving stone obstacles.
rocks = []
for i, (left, right, row, period, phase) in enumerate(ROCK_TRACKS):
    middle = (left + right) / 2
    lane = grid_position(middle, row)
    box(world, lane + Vec3(0, .009, 0), (right-left+.8, .018, .78), tint("806342"))
    for z in (-.37, .37):
        box(world, lane + Vec3(0, .022, z), (right-left+.8, .018, .035), GOLD)
    for j in range(7):
        dx = (j-3) * (right-left+.4)/7
        box(world, lane + Vec3(dx, .024, 0), (.12, .016, .57), GOLD, rotation_y=30)
    rock = Entity(parent=world)
    Entity(parent=rock, model="sphere", scale=ROCK_RADIUS*2, color=tint("515760"))
    # Light seams on the rolling stone make its rotation easy to see.
    box(rock, (0, 0, -.35), (.26, .075, .05), tint("b49a74"), rotation_z=25)
    box(rock, (0, .35, 0), (.08, .05, .28), tint("b49a74"), rotation_y=20)
    rocks.append(rock)

def sync_rocks():
    for i, rock in enumerate(rocks):
        rx, ry = rock_position(i, state.elapsed)
        rock.position = grid_position(rx, ry, ROCK_RADIUS + .025)
        rock.rotation_z = -degrees((rx - ROCK_TRACKS[i][0]) / ROCK_RADIUS)

gates = []
for x, row in GATES:
    root = Entity(parent=world, position=grid_position(x, row))
    box(root, (0, 0.48, 0), (0.16, 1.08, 0.86), WOOD)
    for z in (-0.32, 0.32):
        box(root, (0, 0.48, z), (0.19, 1.00, 0.09), GOLD)
    box(root, (-0.11, 0.53, 0), (0.12, 0.23, 0.23), GOLD, rotation_x=45)
    gates.append(root)

keys = []
for x, row in KEYS:
    root = Entity(parent=world, position=grid_position(x, row, 0.42))
    box(root, (0, -0.05, 0), (0.10, 0.54, 0.10), GOLD)
    box(root, (0.10, -0.22, 0), (0.22, 0.09, 0.10), GOLD)
    Entity(parent=root, model="sphere", position=(0, 0.26, 0),
           scale=0.24, color=MINT)
    keys.append(root)

chests = []
for x, row in TREASURES:
    root = Entity(parent=world, position=grid_position(x, row))
    box(root, (0, .035, 0), (.76, .07, .60), DARK)
    box(root, (0, 0.20, 0), (0.62, 0.38, 0.48), WOOD)
    box(root, (0, 0.40, 0), (0.65, 0.09, 0.51), GOLD)
    box(root, (0, 0.49, 0), (0.60, 0.17, 0.46), WOOD)
    box(root, (0, 0.59, 0), (0.12, 0.04, 0.47), GOLD)
    for dx in (-.22, .22):
        box(root, (dx, .22, -.245), (.065, .37, .04), GOLD)
        box(root, (dx, .57, 0), (.065, .045, .48), GOLD)
    box(root, (0, 0.32, -0.25), (0.14, 0.18, 0.07), PALE)
    chests.append(root)

# The explorer has a hat, scarf, backpack and arms.
player = Entity(parent=world)
box(player, (0, .012, 0), (.49, .018, .45), DARK)
for x in (-.11, .11):
    box(player, (x, .18, 0), (.16, .33, .19), INK)
box(player, (0, .47, 0), (.40, .37, .25), tint("b45f3d"))
for x in (-.26, .26):
    box(player, (x, .48, 0), (.12, .30, .17), WOOD)
box(player, (0, .65, 0), (.43, .09, .29), MINT)
box(player, (0, .78, 0), (.30, .27, .29), PALE)
box(player, (0, .90, 0), (.47, .07, .42), GOLD)
box(player, (0, .97, 0), (.30, .12, .28), WOOD)
box(player, (0, .45, -.17), (.30, .27, .15), WOOD)
box(player, (0, .48, -.25), (.14, .09, .03), GOLD)

state = GameState()
mode = "menu"

# Screen-space interface.
hud = Entity(parent=camera.ui)
anchor = window.top_left
Entity(parent=hud, model="quad", position=(anchor.x + 0.025, anchor.y - 0.025, 0),
       origin=(-0.5, 0.5), scale=(0.52, 0.13), color=INK)
hud_title = Text("ISLAND EXPEDITION", parent=hud, position=(anchor.x + 0.045, anchor.y - 0.039, -0.04),
                 origin=(-0.5, 0.5), scale=0.85, color=MINT)
stats = Text("", parent=hud, position=(anchor.x + 0.045, anchor.y - 0.078, -0.04),
             origin=(-0.5, 0.5), scale=1.05, color=WHITE)
controls = Text("WASD  Move     E  Open gate     R  Restart     Esc  Pause",
                parent=hud, position=(0, -0.465, -0.04), origin=(0, 0), scale=0.82, color=WHITE)
Entity(parent=hud, model="quad", position=(0, -0.465, 0), scale=(0.80, 0.055), color=INK)
notice_bg = Entity(parent=hud, model="quad", position=(0, -0.38, 0),
                   scale=(0.62, 0.05), color=INK, enabled=False)
notice = Text("", parent=hud, position=(0, -0.38, -0.04), origin=(0, 0), scale=1.1, color=PALE)

overlay = Entity(parent=camera.ui)
Entity(parent=overlay, model="quad", scale=(4, 2), z=0.12,
       color=color.rgba(0.035, 0.09, 0.11, 0.65))
Entity(parent=overlay, model="quad", scale=(0.78, 0.53), z=0.08, color=INK)
Entity(parent=overlay, model="quad", position=(0, 0.254, 0.04),
       scale=(0.78, 0.012), color=GOLD)
heading = Text("", parent=overlay, position=(0, 0.17, -0.04), origin=(0, 0),
               scale=2.15, color=PALE)
subheading = Text("", parent=overlay, position=(0, 0.075, -0.04), origin=(0, 0),
                  scale=1.0, color=WHITE)
instructions = Text("", parent=overlay, position=(0, -0.015, -0.04), origin=(0, 0),
                    scale=0.9, color=MINT)

def sync_world():
    player.position = grid_position(state.x, state.row)
    sync_rocks()
    player.visible = state.immunity <= 0 or int(state.immunity * 10) % 2 == 0
    for i, obj in enumerate(keys):
        obj.enabled = i not in state.collected_keys
    for i, obj in enumerate(chests):
        obj.enabled = i not in state.collected_treasures
    for i, obj in enumerate(gates):
        obj.enabled = i not in state.open_gates

def start_game():
    global state, mode
    state = GameState()
    mode = "playing"
    player.rotation_y = 0
    sync_world()
    state.message("Avoid the marked rock lanes")
    overlay.enabled = False
    hud.enabled = True
    target = grid_position(state.x, state.row, 0.15)
    camera.position = target + Vec3(0, 15, -14)
    camera.look_at(target)

def show_overlay(screen):
    global mode
    mode = screen
    overlay.enabled = True
    hud.enabled = False
    if screen == "menu":
        heading.text = "TREASURE HUNT"
        subheading.text = "ISLAND EXPEDITION"
        instructions.text = "Collect 5 treasures. Avoid rolling rocks.\nWASD to move  |  E to open a nearby gate"
        primary.text = "PLAY"
    elif screen == "pause":
        heading.text = "PAUSED"
        subheading.text = "Your expedition is on hold."
        instructions.text = "Enter to resume  |  R to restart"
        primary.text = "RESUME"
    else:
        heading.text = "TREASURE FOUND!"
        subheading.text = "All five treasures collected."
        instructions.text = f"Expedition time: {state.elapsed:.1f} seconds"
        primary.text = "PLAY AGAIN"

def primary_action():
    global mode
    if mode == "pause":
        mode = "playing"
        overlay.enabled = False
        hud.enabled = True
    else:
        start_game()

primary = Button(parent=overlay, model="quad", position=(0, -0.135, -0.05),
                 scale=(0.28, 0.065), text="PLAY", color=GOLD, text_color=INK,
                 on_click=primary_action)
quit_button = Button(parent=overlay, model="quad", position=(0, -0.214, -0.05),
                     scale=(0.19, 0.046), text="QUIT", color=CAP, text_color=WHITE,
                     on_click=application.quit)

def input(key):
    if key == "enter" and mode != "playing":
        primary_action()
    elif key == "escape":
        if mode == "playing":
            show_overlay("pause")
        elif mode == "pause":
            primary_action()
        elif mode == "menu":
            application.quit()
        elif mode == "won":
            show_overlay("menu")
    elif key == "r" and mode in ("playing", "pause", "won"):
        start_game()
    elif key == "e" and mode == "playing":
        state.interact()
        sync_world()

def update():
    if mode == "menu":
        target = Vec3(0, 0, 0)
        camera.position = target + Vec3(0, 23, -22)
        camera.look_at(target)
    elif mode == "playing":
        dx = held_keys["d"] - held_keys["a"]
        dy = held_keys["s"] - held_keys["w"]
        state.move(dx, dy, time.dt)
        if dx or dy:
            player.rotation_y = degrees(atan2(dx, -dy))
        sync_world()
        for i, obj in enumerate(keys):
            if obj.enabled:
                obj.rotation_y = state.elapsed * 75 + i * 25
                obj.y = 0.43 + sin(state.elapsed * 3 + i) * 0.045
        target = grid_position(state.x, state.row, 0.15)
        desired = target + Vec3(0, 15, -14)
        camera.position += (desired - camera.position) * min(1, time.dt * 5)
        camera.look_at(target)
        stats.text = f"Treasure {len(state.collected_treasures)}/{len(TREASURES)}    Keys {state.keys_left}    Hits {state.hits}"
        notice_bg.enabled = state.notice_left > 0
        notice.text = state.notice if state.notice_left > 0 else ""
        if state.won:
            show_overlay("won")

sync_world()
show_overlay("menu")
app.run()
