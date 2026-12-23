"""Sample a registered E57 as a small, binary PLY in its original frame."""
import argparse
from pathlib import Path

import numpy as np
from pye57 import E57, libe57
from pye57.e57 import convert_spherical_to_cartesian

XYZ = ("cartesianX", "cartesianY", "cartesianZ")
RAE = ("sphericalRange", "sphericalAzimuth", "sphericalElevation")
RGB = ("colorRed", "colorGreen", "colorBlue")
CHUNK = 200_000


def chunks(doc, h, color):
    fields = set(h.point_fields)
    coords = XYZ if fields.issuperset(XYZ) else RAE
    if not fields.issuperset(coords):
        raise ValueError("Expected Cartesian or spherical coordinates")
    invalid = "cartesianInvalidState" if coords == XYZ else "sphericalInvalidState"
    names = list(coords) + ([invalid] if invalid in fields else [])
    if color:
        names.extend(RGB)
        low, high = 0, 255
        if h.node.isDefined("colorLimits"):
            limits = h["colorLimits"]
            low, high = (np.array([limits[c + suffix].value() for c in RGB], float)
                         for suffix in ("Minimum", "Maximum"))
            if np.any(high <= low):
                raise ValueError("Invalid E57 RGB limits")

    # Low-level reads give local coordinates. Apply each stored pose once.
    arrays = {key: np.empty(CHUNK, dtype=np.float64) for key in names}
    buffers = libe57.VectorSourceDestBuffer()
    for key, values in arrays.items():
        buffers.append(libe57.SourceDestBuffer(doc.image_file, key, values, CHUNK, True, True))
    reader = h.points.reader(buffers)
    count = 0
    try:
        while (n := reader.read()):
            count += n
            xyz = np.column_stack([arrays[k][:n] for k in coords])
            if coords == RAE:
                xyz = convert_spherical_to_cartesian(xyz)
            if h.has_pose():
                xyz = doc.to_global(xyz, h.rotation, h.translation)
            valid = np.isfinite(xyz).all(axis=1)
            if invalid in arrays:
                valid &= arrays[invalid][:n] == 0
            rgb = None
            if color:
                raw = np.column_stack([arrays[c][:n] for c in RGB])[valid]
                rgb = np.rint((raw - low) * 255 / (high - low)).clip(0, 255).astype("u1")
            yield xyz[valid], rgb
    finally:
        reader.close()
    if count != h.point_count:
        raise IOError("Incomplete station read")


def sample(doc, cap, seed):
    scans = [doc.get_header(i) for i in range(doc.scan_count)]
    scans = [h for h in scans if h.point_count]
    channels = {len(set(h.point_fields).intersection(RGB)) for h in scans}
    if channels not in ({0}, {3}):
        raise ValueError("Need nonempty scans with consistent RGB or all XYZ only")
    color = channels == {3}
    dtype = [(k, "<f8") for k in "xyz"]
    if color:
        dtype += [(k, "u1") for k in ("red", "green", "blue")]
    points = np.empty(0, dtype=dtype)
    keys = np.empty(0)
    rng = np.random.default_rng(seed)
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    total = 0

    for station, h in enumerate(scans, 1):
        before = total
        for xyz, rgb in chunks(doc, h, color):
            n = len(xyz)
            if n == 0:
                continue
            total += n
            lo = np.minimum(lo, xyz.min(axis=0))
            hi = np.maximum(hi, xyz.max(axis=0))
            block = np.empty(n, dtype=dtype)
            block["x"], block["y"], block["z"] = xyz.T
            if color:
                block["red"], block["green"], block["blue"] = rgb.T
            # The smallest random keys across ALL scans form a uniform point sample.
            keys = np.concatenate((keys, rng.random(n)))
            points = np.concatenate((points, block))
            if len(keys) > cap:
                keep = np.argpartition(keys, cap - 1)[:cap]
                keys, points = keys[keep], points[keep]
        pose = "pose applied" if h.has_pose() else "no pose, coordinates kept"
        print(f"Station {station}: {total - before:,}/{h.point_count:,} valid, {pose}")

    if not total:
        raise ValueError("No valid spatial points")
    print(f"{total:,} valid points, bounds in metres: {lo} to {hi}")
    return points.astype(dtype, copy=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--max-points", type=int, default=200_000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.max_points < 1 or args.seed < 0:
        parser.error("Use a positive point limit and a nonnegative seed")
    if args.source.suffix.lower() != ".e57" or args.output.suffix.lower() != ".ply":
        parser.error("Expected an input.e57 and a new output.ply")
    if args.output.exists():
        parser.error("Output already exists. Choose a new filename")
    with E57(str(args.source), mode="r") as doc:
        rows = sample(doc, args.max_points, args.seed)
    header = ["ply", "format binary_little_endian 1.0", f"element vertex {len(rows)}"]
    for name in rows.dtype.names:
        kind = "double" if name in "xyz" else "uchar"
        header.append(f"property {kind} {name}")
    with args.output.open("xb") as stream:
        stream.write(("\n".join(header) + "\nend_header\n").encode("ascii"))
        rows.tofile(stream)
    print(f"Wrote {len(rows):,} vertices ({', '.join(rows.dtype.names)}) to {args.output}")


if __name__ == "__main__":
    main()
