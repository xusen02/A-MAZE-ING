import sys
from mazegen import Generate
from solver import Solver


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

    print(f"\nMaze saved to: {maze.output_file}")

    if path is None:
        print("No valid path found.")
    else:
        print("Shortest path:", "".join(path))
        print("Shortest distance:", len(path), "steps")

    solver.interactive_display(path)


if __name__ == "__main__":
    try:
        main()

    except (ValueError, OSError) as error:
        print(f"Error: {error}")
        sys.exit(1)