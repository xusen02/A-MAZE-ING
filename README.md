*This project has been created as partof the 42 curriculum by  txu-sen and mbin-mus*

Project: a_maze_ing

## Description

**a_maze_ing** is a Python project focused on maze generation and solving.

The project aims to generate mazes, represent their structure, and provide solutions through pathfinding algorithms.

It is designed to demonstrate programming concepts such as:
- Maze generation algorithms.
- Graph traversal and pathfinding.
- Data structures and algorithms.
- Python programming and modular design.

## Features

- Maze generation.
- Maze representation and visualization.
- Maze-solving functionality.
- Pathfinding algorithms.
- Automated project management using Makefile.

## Requirements

- Python 3.10 or higher.
- pip
- Make
- flake8
- mypy

## Project Structure

```text
a_maze_ing/
├── Makefile
├── LICENSE.md
├── README.md
├── .gitignore
├── requirements.txt
├── a_maze_ing.py
└── render.py
└── solver.py
└── mazegen.py



## Installation

Clone the repository:

```bash
git clone <repository-url>
cd a_maze_ing
```

Install dependencies:

```bash
make install
```

Alternatively, create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

## Usage

Run the project:

```bash
make run
```

Run in debug mode:

```bash
make debug
```

## Testing

Run your test suite (if configured):

```bash
python3 -m pytest
```

## Code Quality

Run mandatory linting checks:

```bash
make lint
```

Run strict linting checks:

```bash
make lint-strict
```

## Cleanup

Remove Python cache files and temporary directories:

```bash
make clean
```

## 📋 Makefile Commands

| Command | Description |
|---|---|
| `make install` | Install project dependencies |
| `make run` | Execute the main program |
| `make debug` | Run with Python debugger |
| `make clean` | Remove temporary files and caches |
| `make lint` | Run flake8 and mypy checks |
| `make lint-strict` | Run strict mypy checks |

## 📜 License

This project is licensed under the MIT License.

See [LICENSE.md](LICENSE.md) for more information.
---
