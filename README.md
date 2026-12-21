# Treasure Hunt 3D

A small 3D island adventure built with Python and Ursina. Explore a walled island, collect keys, open gates, and find all five treasure chests while avoiding rolling rocks.

[راهنمای فارسی](README.fa.md) · [Project report (Persian)](docs/project-report-fa.txt)

![Gameplay on the island](docs/screenshots/gameplay.png)

<details>
<summary>More screenshots</summary>

### Main menu

![Main menu](docs/screenshots/main-menu.png)

### Island paths

![Island paths](docs/screenshots/island-path.png)

</details>

## Features

- A 3D island with textured sand, walls, water, and a follow camera
- Five treasures, three keys, and three locked gates
- Moving rock hazards and checkpoints
- Pause, restart, and a victory screen
- Procedurally generated textures included in the repository
- Automated tests for the game rules

## Requirements

- Python 3.12 (64-bit recommended on Windows)
- A desktop environment with graphics support
- The dependencies listed in `requirements.txt`

## Run on Windows

Open Command Prompt in the project folder, then run

~~~bat
py -3.12 -m venv .venv312
.venv312\Scripts\activate.bat
python -m pip install -r requirements.txt
python main.py
~~~

If the `py` launcher is unavailable, use `python -m venv .venv312` after checking that `python --version` reports Python 3.12. Keep the `assets` folder beside `main.py`.

## Controls

| Key | Action |
| --- | --- |
| Enter | Start or resume |
| W / A / S / D | Move |
| E | Open a nearby gate if you have a key |
| Esc | Pause or resume |
| R | Restart |

Collect all five chests to win. A rock hit returns you to the last collected key or the start. Collected items are kept, and a short immunity period prevents immediate repeat hits.

## Build a Windows executable

After installing the requirements in the virtual environment, run

~~~bat
build_exe.bat
~~~

The build script uses PyInstaller. The executable is placed at `dist\TreasureHunt3D\TreasureHunt3D.exe`. Keep the entire `dist\TreasureHunt3D` folder together when moving the game to another Windows computer.

## Run the tests

~~~bat
python -m unittest -v
~~~

The tests check item placement, reachability, collisions, gates, and moving rocks. They use Python's built-in unittest module.

## Project structure

~~~text
treasure-hunt-3d/
├── main.py                  # 3D scene, camera, input, and interface
├── level.py                 # Map data and game rules
├── generate_textures.py     # Generates the PNG textures
├── test_level.py            # Tests for the game rules
├── requirements.txt         # Python dependencies
├── build_exe.bat            # Windows build script
├── assets/                  # Textures used by the game
└── docs/
    ├── project-report-fa.txt
    └── screenshots/
~~~

The included textures are ready to use. To regenerate them, run `python generate_textures.py`.

## Implementation notes

The map is a 21 × 15 grid. The game checks the player's position against walls and closed gates, and uses distance checks for collecting items and hitting rocks. Rock positions follow a sine function over time. This project does not use a trained machine learning model or a training dataset.

Screenshots were captured from the running Ursina scene at selected game positions.
