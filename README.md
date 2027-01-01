# PIP mannequin robot

Print-in-place humanoid with realistic proportions, about 16 cm tall. PLA, FlashForge Creator 5.

- `print/robot_all.zip` : normal and Dummy 13 compatible versions, tests, stands, settings note
- `print/robot_clearance_5.zip` : five full bodies on one 256 mm plate. Dots 1-5 = 0.20 / 0.25 / 0.30 / 0.35 / 0.40 mm
- `print/elbow_clearance_5.stl` : elbow joint clearance test
- `variants/`, `dummy13/`, `addons/` : models
- `source/` : scripts and part files (work in progress)

Settings: 0.16 mm layers (first 0.2), 2 walls, 100% infill, no support, no brim.

Status: nothing printed or sliced-verified for the clearance plate. Hip area is unfinished, and `source/` is partway through that change, so it does not reproduce the shipped models exactly.

Dummy 13 compatibility uses joint dimensions from Dummy 13 v1.0 by soozafone / Lucky 13 Toys, CC BY 4.0:
https://makerworld.com/en/models/638587-dummy-13-version-1-0

## 資料
- [調べたこと](docs/RESEARCH.md)
- [作るまでの流れ](docs/PROCESS.md)
