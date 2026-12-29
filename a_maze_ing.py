
import random
import sys
<<<<<<< HEAD

from mazegen import Generate
=======
from mazegen import MazeGenerator
>>>>>>> origin/main
from solver import Solver
from render import MazeDisplay


def create_new_maze(config_file):

    # Generate a new random seed.
    new_seed = random.SystemRandom().randrange(2 ** 32)

    # Generate a new maze.
    maze = Generate(
        config_file,
        seed=new_seed
    )

    # Solve the maze using BFS.
    solver = Solver(maze)

    path = solver.solve()

    # Update maze.txt.
    solver.write_maze(path)

    print(f"New seed: {new_seed}")

    return maze, path


def main():

    if len(sys.argv) != 2:
        raise ValueError(
            "Usage: python3 a_maze_ing.py config.txt"
        )

    config_file = sys.argv[1]

    # Generate the initial maze using config.txt seed.
    maze = Generate(config_file)

    # Find shortest path.
    solver = Solver(maze)

    path = solver.solve()

    # Save maze and solution.
    solver.write_maze(path)

    # Start interactive terminal display.
    display = MazeDisplay(
        maze,
        path,
        regenerate_callback=lambda: create_new_maze(
            config_file
        )
    )

    display.run()


if __name__ == "__main__":

    try:
        main()

    except (ValueError, OSError, RuntimeError) as error:

        print(f"Error: {error}")
        sys.exit(1)
