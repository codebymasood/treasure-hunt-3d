import unittest
from collections import deque
from level import WIDTH, HEIGHT, WALLS, START, KEYS, TREASURES, GATES, GameState, ROCK_TRACKS, ROCK_RADIUS, RADIUS, rock_position


class LevelTests(unittest.TestCase):
    def test_positions(self):
        locations = [tuple(map(int, START)), *KEYS, *TREASURES, *GATES]
        self.assertEqual(len(locations), len(set(locations)))
        self.assertTrue(all(0 <= x < WIDTH and 0 <= y < HEIGHT and (x, y) not in WALLS
                            for x, y in locations))

    def test_all_items_reachable_in_order(self):
        queue = deque([(int(START[0]), int(START[1]), frozenset(), frozenset())])
        visited, reached_treasures, reached_gates = set(), set(), set()
        while queue:
            x, y, keys, gates = queue.popleft()
            state = GameState(x=x, row=y, collected_keys=set(keys), open_gates=set(gates))
            state.collect()
            node = (x, y, frozenset(state.collected_keys), frozenset(state.open_gates))
            if node in visited:
                continue
            visited.add(node)
            reached_treasures.update(state.collected_treasures)
            reached_gates.update(state.open_gates)
            if state.interact():
                queue.append((x, y, frozenset(state.collected_keys), frozenset(state.open_gates)))
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if not state.blocked(nx, ny):
                    queue.append((nx, ny, frozenset(state.collected_keys), frozenset(state.open_gates)))
        self.assertEqual(len(reached_gates), len(GATES))
        self.assertEqual(len(reached_treasures), len(TREASURES))

    def test_wall_and_locked_gate(self):
        state = GameState()
        self.assertTrue(state.blocked(0, 2))
        self.assertTrue(state.blocked(*GATES[0]))
        state.x, state.row = 4, 3
        self.assertFalse(state.interact())
        state.collected_keys.add(0)
        self.assertTrue(state.interact())
        self.assertFalse(state.blocked(*GATES[0]))
        self.assertEqual(state.keys_left, 0)

    def test_walk_through_open_gate(self):
        state = GameState(x=4, row=3)
        state.collected_keys.add(0)
        self.assertTrue(state.interact())
        for _ in range(12):
            state.move(1, 0, 0.05)
        self.assertGreater(state.x, 6)

    def test_rock_tracks_are_periodic_and_clear_of_walls(self):
        for i, (left, right, row, period, _) in enumerate(ROCK_TRACKS):
            for tick in range(101):
                t = period * tick / 100
                x, y = rock_position(i, t)
                self.assertGreaterEqual(x, left - 1e-9)
                self.assertLessEqual(x, right + 1e-9)
                self.assertAlmostEqual(x, rock_position(i, t + period)[0])
                # The rock itself must remain clear of solid tiles.
                for wx, wy in WALLS | set(GATES):
                    near_x = max(wx-.5, min(x, wx+.5))
                    near_y = max(wy-.5, min(y, wy+.5))
                    self.assertGreaterEqual((x-near_x)**2 + (y-near_y)**2, ROCK_RADIUS**2)

    def test_rock_hit_returns_to_checkpoint_without_losing_progress(self):
        state = GameState()
        state.x, state.row = KEYS[0]
        state.collect()
        self.assertEqual(state.checkpoint, KEYS[0])
        state.collected_treasures.add(0)
        state.x, state.row = rock_position(0, .01)
        state.move(0, 0, .01)
        self.assertEqual((state.x, state.row), KEYS[0])
        self.assertEqual(state.hits, 1)
        self.assertGreater(state.immunity, 0)
        self.assertEqual(state.collected_keys, {0})
        self.assertEqual(state.collected_treasures, {0})
        state.x, state.row = rock_position(0, .02)
        state.move(0, 0, .01)
        self.assertEqual(state.hits, 1)

    def test_collision_and_time_cap(self):
        state = GameState()
        for _ in range(60):
            state.move(-1, 0, 1.0)
        self.assertFalse(state.blocked(state.x, state.row))
        self.assertGreater(state.x, 0.5)
        self.assertLessEqual(state.elapsed, 3.01)


if __name__ == "__main__":
    unittest.main()
