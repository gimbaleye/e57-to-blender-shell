# Fit one wall and check the doorway

This exercise uses generated points, so you can try it without a scan. It fits one upright wall and keeps a door opening editable. The dimensions and door position are supplied. It does not detect openings or read E57 files.

## Run

From the repository root, run Blender in a fresh background session. The script uses Blender's Python and bundled NumPy. Tested with Blender 5.3.1.

```sh
blender --background --factory-startup --python-exit-code 1 --python demo/fit_wall.py -- wall-example.blend
```

On macOS you can replace `blender` with `/Applications/Blender.app/Contents/MacOS/Blender`. Choose a new output filename each time. The script refuses to overwrite an existing file.

## Try an edit

Open `wall-example.blend`. In the Outliner, select **Door cutter**. Change its **Location X** from **0.45 m** to **−1 m** in the Item panel. The opening follows the cutter because the wall's Boolean modifier remains live.

## Read the check

The script fits a plane on four out of every five noisy samples. It measures the shortest distance from each remaining point to the triangles of the wall after the cut. A test run printed this line.

```text
Synthetic check | 2068 held out | median 2.78 mm | P95 7.80 mm | 3 ray checks passed
```

These numbers describe the synthetic example only. The check runs before saving and does not update when you edit the scene.

**Why test the opening separately?** A wall could fill the entire doorway and still score well because there are no samples inside the gap. One ray must pass through the doorway. Two others must hit the adjacent wall and the header. This catches a filled opening. Verifying its exact width and height would require additional checks.
