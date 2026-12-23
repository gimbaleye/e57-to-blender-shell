# Make a lightweight PLY for Blender

Start with an **already registered** E57. Run these commands from the repository root in a Python virtual environment. Replace `room.e57` with your own file. The destination directory must exist and the output filename must be new.

```sh
python -m pip install -r tools/requirements.txt
python tools/e57_to_ply.py room.e57 reference.ply --max-points 200000 --seed 42
```

Use a regular Python interpreter outside Blender. Tested with Python 3.13, pye57 0.4.19 and NumPy 2.5.5. The script opens the E57 read-only. It prints valid counts for each nonempty scan and the full valid bounds in metres before writing a binary PLY.

## What to check

1. Check the station count, pose messages and overall dimensions. Each stored station pose is applied once. Missing poses leave that scan in its stored coordinates. The script performs no registration, axis changes or recentering.
2. Import the PLY at unit scale. For a Z-up project use Y forward and Z up. Compare two distant corners and one opening against the textured model before fitting anything. If a cloud uses large geographic coordinates, plan a shared local offset for all sources before editing in Blender.
3. Keep the E57 for detailed fitting. Uniform random sampling gives dense areas more points. Thin rails and narrow recesses can disappear in a preview. Reuse the same file, seed, cap and package versions for a repeatable sample.

## Scope

The reader processes Cartesian or spherical records in chunks, discarding invalid or nonfinite positions. The PLY carries XYZ and, where available, 8-bit RGB scaled from the declared colour limits (default 0–255). All nonempty scans must have complete RGB or all must be uncoloured. Check colour validity separately on scans with incomplete imagery. The PLY omits poses, station IDs, images, intensity and normals. It contains vertices only.

This is a standalone teaching utility. Its random sample can differ from the working copy used in the case study.

## Run the sampler tests without a scan

After installing the dependencies, run from the repository root.

```sh
python -m unittest discover -s tests -v
```

The tests create a two-station E57 in a temporary directory. They check the coordinate transform, color channels, invalid-point filtering, sample size, reproducibility and protection against overwriting an existing file.
