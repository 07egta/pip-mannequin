# PIP mannequin robot

Print-in-place humanoid with realistic proportions, about 16 cm tall. PLA, FlashForge Creator 5.

![front, side and back](docs/images/gen7_views.png)
![poses](docs/images/gen7_poses.png)

- `print/robot_all.zip` : normal and Dummy 13 compatible versions, tests, foot stand, settings note
- `print/robot_clearance_5.zip` : five full bodies on one 256 mm plate. Dots on the chest 1-5 = 0.20 / 0.25 / 0.30 / 0.35 / 0.40 mm
- `print/elbow_clearance_5.stl` : elbow joint clearance test, five elbows, dots 1-5 as above
- `variants/articulated_clean_no_sockets.3mf` : the current figure (gen7.10) as 3MF
- `variants/robot_nurbs.step` : the whole outer body as solids made of NURBS surfaces (no joints inside; for CAD, not for printing)
- `variants/robot_parts_step.zip` : the 19 printed parts with their joints as STEP (flat facets, 79 MB unpacked)
- `print/` and `dummy13/d13_figure.3mf` still hold the previous version (gen7.1)
- `variants/` (others), `addons/` : earlier generations. The stands in `addons/` need the old back socket and do not fit gen7
- `source/gen7/` : scripts that reproduce the current figure. `source/gen6`, `mh`, `parts` : earlier generation

Settings: 0.16 mm layers (first 0.2), 6 walls, 100% infill, no support, no brim, elephant-foot compensation 0.15.

Status: **never printed.** Checked by calculation and by slicing with PrusaSlicer only. See [gen7](docs/GEN7.md).

Dummy 13 compatibility uses joint dimensions from Dummy 13 v1.0 by soozafone / Lucky 13 Toys, CC BY 4.0:
https://makerworld.com/en/models/638587-dummy-13-version-1-0
Body data: MakeHuman base mesh and targets, CC0.

## 資料
- [今の版(gen7)の設計と検査](docs/GEN7.md)
- [調べたこと](docs/RESEARCH.md)
- [作るまでの流れ](docs/PROCESS.md)
