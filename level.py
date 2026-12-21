"""Level data and game rules. Coordinates are (column, row) on the island."""
from dataclasses import dataclass, field
from math import hypot, sin, tau

WIDTH, HEIGHT = 21, 15
START = (2.0, 12.0)
KEYS = ((3, 10), (8, 3), (13, 11))
TREASURES = ((2, 3), (7, 11), (12, 4), (17, 3), (18, 11))
GATES = ((5, 3), (10, 7), (15, 10))
GATE_INDEX = {tile: i for i, tile in enumerate(GATES)}

_walls = {(x, y) for x in range(WIDTH) for y in range(HEIGHT)
          if x in (0, WIDTH - 1) or y in (0, HEIGHT - 1)}
_walls.update((x, y) for x in (5, 10, 15) for y in range(1, HEIGHT - 1))
_walls.update((x, 6) for x in (1, 2))
_walls.update((x, 8) for x in (6, 7, 8))
_walls.update((x, 6) for x in (11, 12, 13))
_walls.update((x, 7) for x in (16, 17))
_walls.update(((3, 8), (8, 10), (12, 9), (18, 5), (18, 6)))
WALLS = frozenset(_walls.difference(GATES))

RADIUS = 0.24
SPEED = 3.5
ROCK_RADIUS = 0.39
ROCK_TRACKS = (
    (1.25, 3.75, 7.0, 3.4, 0.0),
    (6.25, 8.75, 6.0, 3.0, 1.2),
    (16.25, 18.75, 9.0, 3.2, 2.4),
)


def rock_position(index, elapsed):
    left, right, row, period, phase = ROCK_TRACKS[index]
    x = (left + right) / 2 + (right - left) / 2 * sin(tau * elapsed / period + phase)
    return x, row


@dataclass
class GameState:
    x: float = START[0]
    row: float = START[1]
    collected_keys: set = field(default_factory=set)
    collected_treasures: set = field(default_factory=set)
    open_gates: set = field(default_factory=set)
    elapsed: float = 0.0
    notice: str = ""
    notice_left: float = 0.0
    checkpoint: tuple = START
    immunity: float = 0.0
    hits: int = 0

    @property
    def keys_left(self):
        return len(self.collected_keys) - len(self.open_gates)

    @property
    def won(self):
        return len(self.collected_treasures) == len(TREASURES)

    def message(self, text):
        self.notice, self.notice_left = text, 2.2

    def blocked(self, x, row):
        # Test a circle against the nearest point of each nearby solid tile.
        for cx in range(int(x - RADIUS - 1), int(x + RADIUS + 2)):
            for cy in range(int(row - RADIUS - 1), int(row + RADIUS + 2)):
                if not (0 <= cx < WIDTH and 0 <= cy < HEIGHT):
                    return True
                tile = (cx, cy)
                if tile not in WALLS and not (tile in GATE_INDEX and GATE_INDEX[tile] not in self.open_gates):
                    continue
                nearest_x = max(cx - 0.5, min(x, cx + 0.5))
                nearest_y = max(cy - 0.5, min(row, cy + 0.5))
                if (x - nearest_x) ** 2 + (row - nearest_y) ** 2 < RADIUS ** 2:
                    return True
        return False

    def move(self, dx, dy, dt):
        if self.won:
            return
        dt = max(0.0, min(dt, 0.05))
        self.elapsed += dt
        self.notice_left = max(0.0, self.notice_left - dt)
        self.immunity = max(0.0, self.immunity - dt)
        magnitude = hypot(dx, dy)
        if magnitude:
            step = SPEED * dt / magnitude
            nx, ny = self.x + dx * step, self.row + dy * step
            if not self.blocked(nx, self.row):
                self.x = nx
            if not self.blocked(self.x, ny):
                self.row = ny
        if self.immunity <= 0:
            for i in range(len(ROCK_TRACKS)):
                rx, ry = rock_position(i, self.elapsed)
                if hypot(self.x - rx, self.row - ry) < RADIUS + ROCK_RADIUS:
                    self.x, self.row = self.checkpoint
                    self.immunity = 1.5
                    self.hits += 1
                    self.message("Rock hit! Returned to checkpoint")
                    break
        self.collect()

    def collect(self):
        for i, (x, y) in enumerate(KEYS):
            if i not in self.collected_keys and hypot(self.x - x, self.row - y) < 0.62:
                self.collected_keys.add(i)
                self.checkpoint = (float(x), float(y))
                self.message("Key collected")
        for i, (x, y) in enumerate(TREASURES):
            if i not in self.collected_treasures and hypot(self.x - x, self.row - y) < 0.68:
                self.collected_treasures.add(i)
                self.message("Treasure collected!")

    def interact(self):
        candidates = [(hypot(self.x - x, self.row - y), i)
                      for i, (x, y) in enumerate(GATES) if i not in self.open_gates]
        if not candidates or min(candidates)[0] > 1.35:
            self.message("Move closer to a locked gate")
            return False
        if self.keys_left <= 0:
            self.message("A key is needed")
            return False
        _, i = min(candidates)
        self.open_gates.add(i)
        self.message("Gate opened")
        return True
