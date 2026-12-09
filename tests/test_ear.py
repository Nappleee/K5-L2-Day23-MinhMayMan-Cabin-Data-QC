"""Ten synthetic cases documented in ket-qua/prompt_ai.md; no images used."""
import sys
import unittest
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc
from cabin_chuan import EAR_DIEM


def synthetic_clip(baseline=.30, interval=None, low=.05, eyes=None,
                   label="open", outside=False):
    frames, points = [], defaultdict(list)
    for frame in range(40):
        changed = interval is not None and interval[0] <= frame <= interval[1]
        frames.append({"clip": "test", "frame": str(frame),
                       "eye": label if changed else "open"})
        for eye, config in EAR_DIEM.items():
            ear = low if changed and (eyes is None or eye in eyes) else baseline
            coordinates = {config["khoe"][0]: (0, 0), config["khoe"][1]: (10, 0)}
            for index, (top, bottom) in enumerate(config["cap"]):
                coordinates[top] = (3 + 4 * index, -5 * ear)
                coordinates[bottom] = (3 + 4 * index, 5 * ear)
            for point, (x, y) in coordinates.items():
                points[("test", frame)].append({
                    "point_id": str(point), "x": str(x), "y": str(y),
                    "occluded": "0", "outside": "1" if changed and outside else "0",
                })
    return {"frames": {"test": frames}, "diem": points}


class EarExamplesTest(unittest.TestCase):
    def check_case(self, expected, **options):
        with patch.object(qc, "FLAGS", []):
            qc.todo4_dms_ear(synthetic_clip(**options))
            self.assertEqual([row["vi_tri"] for row in qc.FLAGS], expected)
            self.assertTrue(all(row["quy_tac"] == "ear_vs_nhan" for row in qc.FLAGS))

    def test_bad_1_both_eyes_merged(self):
        self.check_case(["10-19"], interval=(10, 19))

    def test_bad_2_left_eye(self):
        self.check_case(["15-20"], interval=(15, 20), low=.08, eyes={"mattrai"})

    def test_bad_3_exactly_five_frames(self):
        self.check_case(["5-9"], baseline=.28, interval=(5, 9), low=.06, eyes={"matphai"})

    def test_bad_4_glasses(self):
        self.check_case(["20-27"], baseline=.18, interval=(20, 27))

    def test_bad_5_end_of_clip(self):
        self.check_case(["28-39"], interval=(28, 39), low=.04)

    def test_good_1_low_stable_ear(self):
        self.check_case([], baseline=.17)

    def test_good_2_short_blink(self):
        self.check_case([], interval=(10, 13))

    def test_good_3_correct_closed_label(self):
        self.check_case([], interval=(10, 24), label="closed")

    def test_good_4_occluded_label(self):
        self.check_case([], interval=(10, 19), label="occluded")

    def test_good_5_outside_landmarks(self):
        self.check_case([], interval=(10, 19), outside=True)


if __name__ == "__main__":
    unittest.main()
