import sys
from mazegen import Generate
from solver import Solver


def main() -> None:
    """
    Main controller of A-Maze-ing.

    Generate the maze, find the shortest path,
    write the output file and display the result.
    """

    # Step 1: Check command-line arguments.
    if len(sys.argv) != 2:
        raise ValueError(
            "Usage: python3 a_maze_ing.py config.txt"
        )

    # Step 2: Get the configuration filename.
    config_file = sys.argv[1]

    # Step 3: Generate the maze.
    maze = Generate(config_file)

    # Step 4: Pass the generated maze to Solver.
    solver = Solver(maze)

    # Step 5: Find the shortest path using BFS.
    path = solver.solve()

    # Step 6: Write maze and solution to output file.
    solver.write_maze(path)

    print(f"\nMaze saved to: {maze.output_file}")

    # Step 7: Check the shortest path.
    if path is None:
        print("No valid path found.")
    else:
        print("Shortest path:", "".join(path))
        print("Shortest distance:", len(path), "steps")

    # Step 8: Interactive terminal display.
    # This will be replaced by Pygame later.
    solver.interactive_display(path)


if __name__ == "__main__":
    try:
        main()

    except (ValueError, OSError) as error:
        print(f"Error: {error}")
        sys.exit(1)