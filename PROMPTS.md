# Five prompts for a scan-to-Blender project

These are reusable versions of the instructions we used, rewritten for a new project. Substitute your own filenames. Give the assistant a dedicated working folder, keep originals read-only and review each output before continuing. You can also use these as a manual checklist.

## 1. Inspect the capture

> Inspect the registered E57, textured mesh and available panoramas. List valid points per scan, missing color channels, stored transforms, bounds and units. Preserve the original coordinate frame. Write a new sampled PLY for display. Check the mesh against the point cloud at a known dimension, floor and two distant corners. Report discrepancies before modeling. Do not alter any source.

**Check** that the two corners line up at opposite ends of the space. A single matching corner can hide scale or rotation errors.

## 2. Agree on the plan

> Create separate collections for scan references, point cloud and camera positions. Show horizontal slices at several heights and sections across ambiguous openings. Mark likely beams, windows, voids and obstructions. Label uncertain features. Deliver a dimensioned plan and stop for review.

**Check** one doorway, one ceiling-height span and any shaft or stair opening in the panoramas. Decide which edges represent real partitions.

## 3. Build a small test area

> Start with one confirmed wall and opening. Fit the visible face to a bounded patch of original points. Report the selected point count, fitting method and assumptions about thickness. Create an editable wall with a named live Boolean cutter. Check the opening from both sides. Save a new version and reopen it. Pause before building the remaining surfaces.

**Check** that you can move the cutter and that the wall face stays on the scan. Then repeat for the approved plan with separate walls, slabs, ceilings, sills and beams.

## 4. Audit and revise

> Document exclusion masks, point assignments and retained counts. Measure unsigned distance in millimeters from each retained scan point to the evaluated triangles of its assigned surface. Show group medians, P95, a pooled result and a map of the largest discrepancies. Check openings and clearances independently. Before changing a flagged area, show the point evidence and a section. After approval, compare the old and new geometry using the same points.

**Check** for coherent patterns, such as a strip along a window head. Keep unsupported details on a site-verification list. Set review limits for your own purpose.

## 5. Separate existing conditions from design

> Freeze the approved reconstruction. Work on a new copy for the design concept. Keep references available but hidden, and match the camera across the scan, shell and proposed interior. Clearly label proposed features. Confirm that the reviewed source is unchanged.

**Check** that every proposed addition disappears when you switch back to the original shell.
