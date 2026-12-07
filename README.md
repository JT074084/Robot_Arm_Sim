# Robot Arm Sim

Learning project: 2D robot-arm simulations in Python and Pygame, written while figuring out inverse kinematics for a two-arm draw bot.

<!-- TODO: add a screenshot or short GIF at docs/demo.gif (or update this path). -->

## Requirements

- Python 3.12 or later (the draw-bot sim uses f-string syntax that older Pythons reject)
- [pygame](https://pypi.org/project/pygame/)
- [pygame-widgets](https://pypi.org/project/pygame-widgets/) (only needed for the two-arm sim)

```bash
pip install pygame pygame-widgets
```

## What's in this repo

### `arm_link.py` — 2-link planar arm

A single 2-DOF arm with two equal 0.6 m links.

```bash
python arm_link.py
```

- Click the window to set a target.
- The end effector moves smoothly toward the click, and analytic IK updates the joint angles.
- A circle shows the maximum reach. The target is green if it is reachable and red if it is not.

### `two_bar_draw_bot_sim.py` — two-arm draw-bot sim

Two 2-link arms share a target, like a five-bar draw bot. Dimensions are in millimeters (2 screen pixels = 1 mm): 70 mm upper arms, 110 mm forearms, bases 112.5 mm apart.

```bash
python two_bar_draw_bot_sim.py
```

- On startup, the arms trace the rectangular reach box, then move to its center.
- Click to move the shared target. Both arms solve IK for that point.
- **Drawing** traces the path of the hands.
- **Recording** is a toggle only; it does not save a file yet.
- The HUD shows tip gap (mm), joint angles, and the current target.

Inner and outer reach circles and the reach box are drawn so you can see the workspace.

### `testing.py` — IK calculator

A small command-line script that prints left and right joint angles in degrees for a hardcoded target. Arm lengths here (80 mm / 120 mm) are not the same as in the graphical sim.

```bash
python testing.py
```

`saved_drawings.json` is an empty placeholder from the unfinished recording feature and is not used.

## License

MIT. See [LICENSE](LICENSE).
