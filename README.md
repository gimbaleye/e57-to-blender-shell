# From an E57 point cloud to an editable Blender shell

Move a doorway without rebuilding its wall. This walkthrough shows how we used a registered LiDAR scan to model an empty home in Blender, and how we found a missing ceiling detail by mapping the fit errors.

**Start with [one wall in Blender](demo/README.md)** or **[sample your own E57](tools/README.md)**. These are two independent examples. A full home still needs a reviewed floor plan and decisions about what the scan shows.

![An illustrated blue point cloud transitions into the white Blender shell of the same room.](images/lidar-to-blender.jpg)

*The cover is an AI-generated illustration based on project frames. The ceiling maps below use measured project data.*

## Try it without a scanner

From the repository root, run the following command with Blender on your PATH. On macOS you can use `/Applications/Blender.app/Contents/MacOS/Blender` in place of `blender`.

```sh
blender --background --factory-startup --python-exit-code 1 --python demo/fit_wall.py -- wall-example.blend
```

Open `wall-example.blend`, select **Door cutter** and change **Location X** from 0.45 m to −1 m. The opening follows the cutter. The script fits an upright wall to synthetic points, checks the surface against held-out samples and tests the doorway with three rays. It uses a supplied door size and position.

## Choose a starting point

| Your goal | Guide | What you get |
| --- | --- | --- |
| Edit a doorway | [Blender demo](demo/README.md) | A wall with a live Boolean opening, generated in a new file |
| Inspect a registered E57 | [Python sampler](tools/README.md) | A lightweight PLY in the original coordinate frame |
| Plan a full reconstruction | [Five prompts and review steps](PROMPTS.md) | A workflow you can adapt with a coding assistant |

## What the scan revealed

We captured the home from 11 stations with a [Realsee Galois M2](https://www.realsee.ai/pages/galois-m2). OpenAI Codex helped us write and revise Python scripts. Our team reviewed the floor plan, interpreted the openings and decided which discrepancies warranted a change. The original home scans, panoramas, Blender files and project-specific scripts remain private.

The median distance for the ceiling over a glazed bay was only **2.93 mm**. We mapped the larger distances back onto the ceiling and saw an L running along both window heads. The scan showed a drop of roughly 150 mm.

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
