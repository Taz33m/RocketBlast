import unittest
from types import SimpleNamespace

from HandTracking import raised_fingers
from Warbler import Flight, GROUND, SHIP_X, WALL_WIDTH


class FlightTests(unittest.TestCase):
    def test_clear_scores_once(self):
        game = Flight()
        game.boost()
        game.walls = [(SHIP_X - WALL_WIDTH, game.y)]
        for _ in range(30):
            game.tick()
        self.assertEqual(game.score, 1)

    def test_hit_before_passing(self):
        game = Flight()
        game.boost()
        game.walls = [(SHIP_X, game.y + 140)]
        game.tick()
        self.assertEqual(game.state, "over")
        self.assertEqual(game.score, 0)

    def test_pause_freezes_flight(self):
        game = Flight()
        game.boost()
        game.pause()
        game.tick()
        self.assertEqual(game.distance, 0)
        game.pause()
        game.tick()
        self.assertGreater(game.distance, 0)

    def test_floor_ends_run(self):
        game = Flight()
        game.boost()
        for _ in range(240):
            game.tick()
        self.assertEqual(game.state, "over")
        self.assertGreater(game.y, GROUND - 22)

    def test_gestures_ignore_thumb(self):
        points = [SimpleNamespace(y=0.5) for _ in range(21)]
        points[4].y = points[8].y = 0.1
        self.assertEqual(raised_fingers(points), 1)
        points[12].y = points[16].y = 0.1
        self.assertEqual(raised_fingers(points), 3)
