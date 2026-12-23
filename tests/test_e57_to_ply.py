"""Exercise the public E57 sampler with generated data in a temporary directory."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from pye57 import E57


TOOL = Path(__file__).resolve().parents[1] / "tools" / "e57_to_ply.py"
PLY_RGB = np.dtype([("xyz", "<f8", (3,)), ("rgb", "u1", (3,))])


class SamplerTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)
        self.scan = self.path / "two-stations.e57"
        self.xyz = np.array([[1., 0., 2.], [2., 1., 0.], [3., 2., 1.], [1., 2., 2.]])
        self.rgb = np.array([[1, 2, 3], [20, 30, 40], [70, 90, 150], [255, 0, 0]], dtype="u1")
        data = {f"cartesian{k}": v.copy() for k, v in zip("XYZ", self.xyz.T)}
        for channel, values in zip(("Red", "Green", "Blue"), self.rgb.T):
            data["color" + channel] = values.copy()
        data["cartesianInvalidState"] = np.array([0, 0, 0, 1], dtype="i1")
        with E57(str(self.scan), mode="w") as doc:
            doc.write_scan_raw(data)
            doc.write_scan_raw(
                data,
                rotation=np.array([0.5**0.5, 0., 0., 0.5**0.5]),
                translation=np.array([8., 4., 1.]),
            )

    def convert(self, filename, cap=100, success=True):
        output = self.path / filename
        cmd = [sys.executable, str(TOOL), str(self.scan), str(output),
               "--max-points", str(cap), "--seed", "7"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return output.read_bytes()

    def test_pose_colors_and_invalid_records(self):
        header, payload = self.convert("reference.ply").split(b"end_header\n", 1)
        self.assertIn(b"element vertex 6\n", header)
        values = np.frombuffer(payload, dtype=PLY_RGB)
        # A quarter turn about Z maps (x, y, z) to (-y, x, z).
        x, y, z = self.xyz[:3].T
        second = np.column_stack((8 - y, 4 + x, 1 + z))
        np.testing.assert_allclose(values["xyz"], np.vstack((self.xyz[:3], second)), atol=1e-6)
        np.testing.assert_array_equal(values["rgb"], np.tile(self.rgb[:3], (2, 1)))

    def test_cap_seed_and_overwrite_protection(self):
        original = self.scan.read_bytes()
        first = self.convert("a.ply", cap=4)
        self.assertIn(b"element vertex 4\n", first)
        self.assertEqual(first, self.convert("b.ply", cap=4))
        self.assertEqual(first, self.convert("a.ply", cap=2, success=False))
        self.assertEqual(self.scan.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
