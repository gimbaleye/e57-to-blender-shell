# From an E57 point cloud to an editable Blender shell

**Can AI help turn a LiDAR scan into a Blender model you can edit?** We tested it on an empty home captured from **11 stations** with a [Realsee Galois M2](https://www.realsee.ai/pages/galois-m2). The registered E57 contained **1,987,983 color points**.

OpenAI Codex helped us write Python scripts to fit surfaces and check the results. We built separate walls, floors, ceilings and beams in Blender, with live Boolean cutters for doors and windows. Our team reviewed the floor plan and used panoramas to distinguish a beam from a wall and permanent fixtures from temporary equipment.

**[Watch the 21-second video](https://cdn.shopify.com/videos/c/o/v/352eec6e917e4c3fbdf7f4007c036f89.mp4)** · [Run the Blender demo](demo/README.md) · [Sample your E57](tools/README.md) · [Read the workflow](#how-we-rebuilt-the-room)

> **What you can run here**
>
> One script samples a registered E57 into a PLY. The other fits a wall to synthetic points and creates a movable doorway. The examples run independently. Neither generates the complete home shown below.

[![AI illustration of a blue point cloud aligned with an editable Blender shell](images/lidar-to-blender.jpg)](https://cdn.shopify.com/videos/c/o/v/352eec6e917e4c3fbdf7f4007c036f89.mp4)

*The cover is an AI illustration based on the project. The four frames below come directly from the video.*

## The project in four frames

<table>
<tr>
<td width="50%"><strong>Point cloud</strong> · 00:03.2<br>
<a href="images/01-point-cloud.jpg"><img src="images/01-point-cloud.jpg" alt="Overhead view of the home as registered color points on a dark background"></a></td>
<td width="50%"><strong>Textured scan</strong> · 00:06.8<br>
<a href="images/02-textured-scan.jpg"><img src="images/02-textured-scan.jpg" alt="Textured scan of the unfinished hall looking toward the kitchen window"></a></td>
</tr>
<tr>
<td width="50%"><strong>Editable white shell</strong> · 00:09.5<br>
<a href="images/03-white-shell.jpg"><img src="images/03-white-shell.jpg" alt="Reconstructed hall with separate beams, straight wall faces and window openings"></a></td>
<td width="50%"><strong>Renovation concept</strong> · 00:13.2<br>
<a href="images/04-renovation-concept.jpg"><img src="images/04-renovation-concept.jpg" alt="Design proposal with oak flooring, sofa and kitchen island added to a copy of the shell"></a></td>
</tr>
</table>

[Play the full video (MP4, 21 seconds)](https://cdn.shopify.com/videos/c/o/v/352eec6e917e4c3fbdf7f4007c036f89.mp4). Pause at **00:07.5** and follow the beam over the kitchen as the white model meets the scan. The furniture and lift shown later are design proposals.

The film’s “1.7 M” refers to the **1,716,248 points selected for the [surface fit check](#5-check-the-evaluated-geometry)**. The 3.03 mm median describes the model’s fit to that same capture. Independent accuracy would require separate reference measurements.

## Choose a starting point

| Your goal | What you provide | What you get |
| --- | --- | --- |
| [Move a doorway in Blender](demo/README.md) | Blender with bundled NumPy | A new `.blend` with one wall, a live cutter and checks against synthetic points |
| [View a real scan in Blender](tools/README.md) | Your own registered E57 and Python | A smaller PLY in the original coordinate frame |
| [Plan a full reconstruction](PROMPTS.md) | A scan, visual references and a reviewed plan | Five example prompts with checkpoints for human review |

The original property scans, panoramas, Blender files and project-specific reconstruction scripts remain private. The case study below explains how we used them.

### Try it without a scanner

From the repository root, run Blender in a fresh session. On macOS you can substitute `/Applications/Blender.app/Contents/MacOS/Blender` for `blender`.

```sh
blender --background --factory-startup --python-exit-code 1 --python demo/fit_wall.py -- wall-example.blend
```

Open `wall-example.blend` and select **Door cutter**. Change **Location X** from 0.45 m to −1 m. The opening should follow the cutter. The demo uses a supplied door position and dimensions. It checks the wall against held-out points and casts three rays to check the opening, the adjacent wall and the header.

### Try your own E57

Use a regular Python environment outside Blender. Replace `room.e57` with your source file and choose a new output filename.

```sh
python -m pip install -r tools/requirements.txt
python tools/e57_to_ply.py room.e57 reference.ply --max-points 200000 --seed 42
```

Import `reference.ply` into Blender at unit scale. The sampler works from the file’s coordinates and stored poses. It does not register separate scans, detect walls or feed the synthetic doorway demo. See [input requirements and tests](tools/README.md) for supported fields and limits.

## What the scan revealed

In the first model, the median distance for the ceiling above the bay windows was only **2.93 mm**. We mapped the larger distances back onto the ceiling and saw an L running along both window heads. The scan showed a drop of roughly 150 mm.

![Ceiling distance maps. The red L along the top and right edges largely disappears after adding the soffit.](images/bay-fit.png)

We kept the main ceiling plane and added the L-shaped soffit as a separate object. Then we rechecked the **same 16,954 points** against the original and revised geometry.

| Bay ceiling sample | Median | 95th percentile | Points over 25 mm |
| --- | ---: | ---: | ---: |
| Original plane | 2.93 mm | 147.33 mm | 5,753 |
| Plane plus soffit | 1.88 mm | 9.87 mm | 112 |

The map shows median distances in a 64 × 38 grid viewed from above. Gray cells have no samples. The table uses individual points. The before-and-after comparison covers this patch alone, even though some points now belong to the new soffit.

## How we rebuilt the room

### 1. Check alignment before fitting anything

Our registered [E57 point cloud](https://www.realsee.ai/pages/point-cloud#pc-e57) contained **1,987,983 valid color points**. We applied each station’s stored pose once, kept the original origin and compared the result with a textured OBJ and 11 panoramas. We used a 198,798-point PLY for quick viewport checks and returned to the full-resolution points for measurements.

In Blender, **Forward Y, Up Z, scale 1.0** worked for these exports. Check your own files against a known length, the floor and two distant corners. If the cloud and mesh drift apart, check units, axes and duplicated transforms before fitting. Put the mesh, PLY and camera references in separate collections.

### 2. Review the plan and sections

Take horizontal slices at several heights, then cut vertical sections through uncertain spans. Compare them with the panoramas. A continuous line at ceiling height crossed the kitchen entrance. The view below it showed open space, so we modeled a beam there and kept the passage open. A guarded lift shaft stayed open through the floor.

### 3. Fit one face at a time

For each main wall, use the plan to bound a patch of points near the expected face. Let `u` run along the wall, `v` be height and `d` be the coordinate across the wall. Fit `d = a·u + b·v + c` by least squares. Re-select points by the absolute residual along `d` and refit. For a slab, use X and Y as the predictors and Z as the target.

In this project a typical wall fit started within 56 mm of the expected face. The successive residual limits were 46, 24, 18 and 18 mm. Sparse or implausibly tilted fits needed a simpler estimate and review. Tune those values to your data. These fitting limits are separate from the final review limits.

### 4. Keep the controls editable

Make the observed face coincide with the fitted plane. Extend the solid behind it. Record assumed thickness wherever only one face was visible. Give each wall, slab, ceiling and beam a name. For a door or window, extend a separate cutter through both wall faces and keep the Boolean Difference modifier live. Hide cutters from renders and keep the scan layers available for inspection.

Try moving the cutter in the [wall exercise](demo/README.md). A filled doorway can still give good distances on the surrounding wall because the empty space contains no wall points. The exercise also casts rays through the opening, adjacent wall and header to catch this error.

### 5. Check the evaluated geometry

1. Work in the same world coordinates. Restrict the check to the floor under review. Document equipment and service masks, unmatched points, the 250 mm distance cutoff and local support filtering.
2. For each retained point, find the nearest triangle on its assigned surface group after modifiers. Use the unsigned 3D distance in millimeters. Track which surface each point belongs to and count each point once.
3. Report the median and 95th percentile (P95) per group. Plot where the large distances occur. Keep the same points when evaluating a proposed fix.
4. For the pooled result, take percentiles of all retained point distances. Dense areas contribute more. Averaging the individual group medians would answer a different question.

| Original project, final audit | Result |
| --- | ---: |
| Selected scan points | 1,716,248 |
| Surface groups | 59 |
| Pooled median | 3.03 mm |
| Pooled P95 | 13.61 mm |
| Groups within both project review limits | 48 of 59 |

The groups covered 32 walls, 10 floors, 10 ceiling elements, five beams and two sills. We flagged 11 groups with a median above 10 mm or P95 above 25 mm. The partially obscured bathroom riser still needs a site check.

**Scope.** The same capture guided the reconstruction. These numbers measure fit to selected scan points. They cannot establish scanner accuracy, construction tolerances or completeness. Reproducing the project figures requires the original data, assignments, masks and geometry. The synthetic exercise has its own results.

### 6. Keep the proposal separate

Freeze the reviewed shell and work on a copy for materials, furniture and animation. Keep the camera fixed across the scan and white model for comparison. In our design copy, a proposed home lift occupies the opening that remains guarded and empty in the original shell.
