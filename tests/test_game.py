"""A-Train: recompiler checks and scripted runs of the real game, without a window."""
import unittest

from centris.testing import Harness, M68kRecompilerChecks, crop, pixel_counts

H = Harness(__file__)
TRAIN_RED = 0xDD5511


class RecompilerTest(M68kRecompilerChecks, unittest.TestCase):
    """The recompiler's reading of the original 68000 code."""

    H = H


class GameTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        H.build()

    def play(self, name, lines, data_dir=None):
        """Run the script lines in a fresh data folder and check that the game ends normally."""
        data = data_dir or H.fresh_dir(name + "_data")
        r = H.run_script(name + ".script", [*lines, "quit"], data_dir=data, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[-3000:])
        return data

    def test_track_and_moving_train(self):
        """Lay a section of track, buy a train, place it there and watch it travel along the track."""
        before, track = H.out("before.bmp"), H.out("track.bmp")
        moving = [H.out(f"moving{i}.bmp") for i in range(5)]
        lines = [
            "wait 1100", "click 320 240", "wait 700", "click 300 324", "wait 100", "pace 40", "wait 900",
            f"screenshot {before}",
            "click 15 46", "wait 60", "click 200 350", "wait 40",  # railroad tool: from here...
            "mousemove 230 335", "wait 20", "mousemove 260 320", "wait 20", "mousemove 300 300", "wait 30",
            "click 300 300", "wait 60", "click 78 63", "wait 60",  # ...to here, and close the tool
            f"screenshot {track}",
            "click 15 88", "wait 200", "click 419 373", "wait 100", "click 495 373", "wait 100",  # buy a train
            "click 15 67", "wait 100", "click 240 336", "wait 100", "click 78 63", "wait 10",  # place it
        ]
        for shot in moving:
            lines += [f"screenshot {shot}", "wait 30"]
        self.play("railway", lines)
        self.assertNotEqual(self.rails(before), self.rails(track), "no track was laid")
        self.assertEqual(self.train(track), None)
        positions = [self.train(s) for s in moving]
        self.assertNotIn(None, positions, "the train is not on the track")
        self.assertGreaterEqual(len(set(positions)), 4, f"the train does not move: {positions}")

    def rails(self, shot):
        return crop(shot, 200, 300, 300, 350)

    def train(self, shot):
        """The left edge of the red train on the new track, or None. A red roof nearby is left out."""
        columns = [x for x in range(185, 290) if pixel_counts(shot, x, 300, x + 1, 365).get(TRAIN_RED)]
        return columns[0] if columns else None


if __name__ == "__main__":
    unittest.main()
