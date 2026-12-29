import random
import sys
from mazegen import MazeGenerator
from solver import Solver
from maze_display import MazeDisplay


def create_new_maze(config_file):
    """
    Generate a new maze with a random seed,
    solve it and update the output file.
    """

    # Generate a different random seed.
    new_seed = random.SystemRandom().randrange(
        2 ** 32
    )

    # Create a completely new maze object.
    maze = Generate(
        config_file,
        seed=new_seed
    )

    # Find the shortest path using BFS.
    solver = Solver(maze)

    path = solver.solve()

    # Update the output file.
    solver.write_maze(path)

    print(f"New seed: {new_seed}")

    return maze, path


def main() -> None:
    if len(sys.argv) != 2:
        raise ValueError(
            "Usage: python3 a_maze_ing.py config.txt"
        )

    config_file = sys.argv[1]


    maze = Generate(config_file)

    solver = Solver(maze)

    path = solver.solve()

    solver.write_maze(path)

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

    except (ValueError, OSError) as error:
        print(f"Error: {error}")
        sys.exit(1)