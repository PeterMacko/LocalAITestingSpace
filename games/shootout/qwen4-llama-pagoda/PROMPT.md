Create a 3D voxel pagoda viewer as ONE self-contained file: index.html (HTML + CSS + vanilla JS, no external libraries; draw with the 2D canvas API or raw WebGL). Use your file-writing tool to save it. Test it, then reply with a short summary of how each requirement is met.

SCENE (voxels are unit cubes; voxel (x, y, z) fills the cube from (x, y, z) to (x+1, y+1, z+1); y is up)
1. Ground platform: gray #888888 voxels at y = 0 for every x and z from 0 to 8 (a 9x9 slab).
2. Tier 1 walls: red #c0392b voxels at y = 1 and y = 2, on the BORDER cells of the square x, z in 2..6 (a hollow 5x5 ring, the inside stays empty).
3. Roof 1: dark green #1e8449 voxels at y = 3 for every x, z in 1..7 (a solid 7x7 layer).
4. Tier 2 walls: red #c0392b voxels at y = 4 and y = 5 on the BORDER cells of x, z in 3..5 (a hollow 3x3 ring).
5. Roof 2: dark green #1e8449 voxels at y = 6 for every x, z in 2..6 (a solid 5x5 layer).
6. Spire: gold #f1c40f voxels at x = 4, z = 4 for y = 7, 8 and 9.
No other voxels.

RENDERING
7. Draw every voxel as a solid cube with flat shaded faces: the top face in the voxel's own color, side faces darker (two different shades for the two side directions), so the shape reads as 3D.
8. Correct occlusion: nearer faces hide farther ones from every view angle. Perspective or orthographic projection are both fine.
9. A canvas of at least 600 x 450 CSS pixels; with the default view the whole pagoda is visible inside it.

CAMERA AND CONTROLS
10. The camera orbits the center of the pagoda. Default view: yaw 45 degrees, pitch 30 degrees (looking down from 30 degrees above the horizon), zoom 1.
11. Dragging with the mouse on the canvas rotates the view: horizontal drag changes yaw, vertical drag changes pitch. Pitch is always clamped to 5..85 degrees.
12. The mouse wheel over the canvas zooms in and out (zoom clamped to 0.3..4; zoom 2 makes the pagoda twice as large on screen).
13. A "Reset view" button returns to the default view.

TEST API (required, used by automated tests)
14. window.pagoda = { voxels(), setView(yaw, pitch, zoom), getView(), project(x, y, z), canvas }:
    - voxels() returns an array of [x, y, z, "#rrggbb"] for every voxel in the scene;
    - setView(yawDeg, pitchDeg, zoom) sets the camera (same clamping as the controls) and redraws immediately;
    - getView() returns {yaw, pitch, zoom} in degrees / zoom factor;
    - project(x, y, z) returns [px, py], the position of the 3D point (x, y, z) on the canvas under the current view, in CSS pixels from the canvas's top-left corner;
    - canvas is the canvas element.

Keep the code readable with comments.
