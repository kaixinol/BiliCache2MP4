import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg required")
class BlvTests(unittest.TestCase):
    def convert(self, parts):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root / "player's cache"
            video = cache / "42" / "1" / "lua.flv.bili2api.80"
            video.mkdir(parents=True)
            (video.parent / "entry.json").write_text(
                json.dumps({"title": "sample", "page_data": {}}), encoding="utf-8"
            )
            for index, color in parts:
                subprocess.run(
                    [
                        "ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        f"color={color}:size=32x32:rate=5", "-frames:v", "2",
                        "-c:v", "libx264", "-bf", "0", "-f", "flv", str(video / f"{index}.blv"),
                    ],
                    check=True,
                )
            converter = Path(__file__).resolve().parents[1] / "converter.py"
            subprocess.run(
                [sys.executable, "-X", "utf8", "-B", str(converter), str(cache), "-o", str(root)],
                check=True,
            )
            pixels = subprocess.check_output(
                [
                    "ffmpeg", "-v", "error", "-i", str(root / "sample.mp4"),
                    "-vf", "scale=1:1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
                ]
            )
            return [rgb.index(max(rgb)) for rgb in zip(*[iter(pixels)] * 3)]

    def test_numbered_segments_are_joined_in_numeric_order(self):
        channels = self.convert([(10, "blue"), (2, "green"), (0, "red")])
        self.assertEqual(channels, [0, 0, 1, 1, 2, 2])

    def test_single_segment(self):
        self.assertEqual(self.convert([(0, "red")]), [0, 0])
