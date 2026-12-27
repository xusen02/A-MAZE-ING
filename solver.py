from collections import deque


class Solver:

    def __init__(self, maze):
        self.maze = maze

        self.entry = maze.entry
        self.exit = maze.exit
        self.width = maze.width
        self.height = maze.height
        self.pattern_cells = maze.pattern_cells

    def solve(self) -> list[str] | None:
        """
        Find the shortest path from ENTRY to EXIT
        using Breadth-First Search (BFS).

        Returns:
            list[str]: Shortest path using N, E, S, W.
            None: If no valid path exists.
        """

        # BFS queue
        queue = deque([self.entry])

        # Store each cell's previous cell and direction.
        # Also acts as the visited set.
        parents = {self.entry: None}

        # dx, dy, wall, opposite wall, direction
        directions = [
            (0, -1, 1, 4, "N"),  # North
            (1, 0, 2, 8, "E"),   # East
            (0, 1, 4, 1, "S"),   # South
            (-1, 0, 8, 2, "W")   # West
        ]

        while queue:

            # Step 1: Take the oldest cell.
            x, y = queue.popleft()

            # Step 2: If EXIT is reached,
            # reconstruct the shortest path.
            if (x, y) == self.exit:
                return self.reconstruct_path(parents)

            # Step 3: Explore the four neighbours.
            for dx, dy, wall, opposite, direction in directions:

                nx = x + dx
                ny = y + dy

                neighbour = (nx, ny)

                # Check 1: Inside maze boundaries.
                if not (
                    0 <= nx < self.width
                    and 0 <= ny < self.height
                ):
                    continue

                # Check 2: Cannot enter the 42 pattern.
                if neighbour in self.pattern_cells:
                    continue

                # Check 3: Already visited.
                if neighbour in parents:
                    continue

                # Check 4: Current cell's wall is open.
                if self.maze.maze[y][x] & wall:
                    continue

                # Check 5: Neighbour's opposite wall is open.
                if self.maze.maze[ny][nx] & opposite:
                    continue

                # Remember how we reached this cell.
                parents[neighbour] = (
                    (x, y),
                    direction
                )

                # Add neighbour to the BFS queue.
                queue.append(neighbour)

        # No valid path exists.
        return None


    def reconstruct_path(
        self,
        parents
    ) -> list[str]:
        """
        Reconstruct the shortest path by walking backwards
        from the exit to the entry.
        """

        path = []
        current = self.exit

        while current != self.entry:

            previous, direction = parents[current]

            path.append(direction)

            current = previous

        # We reconstructed exit -> entry.
        # Reverse it to get entry -> exit.
        path.reverse()

        return path


    def get_path_cells(
        self,
        path: list[str] | None
    ) -> list[tuple[int, int]]:
        """
        Convert path directions into ordered cell coordinates.

        This will be used by Pygame to draw
        the shortest path.
        """

        if path is None:
            return []

        movements = {
            "N": (0, -1),
            "E": (1, 0),
            "S": (0, 1),
            "W": (-1, 0)
        }

        x, y = self.entry

        # Include the starting cell.
        cells = [self.entry]

        for direction in path:

            dx, dy = movements[direction]

            x += dx
            y += dy

            cells.append((x, y))

        return cells


    def format_path(
        self,
        path: list[str] | None
    ) -> str:
        """
        Format ENTRY, EXIT and shortest path
        for the output file.
        """

        if path is None:
            path_string = "No path found"
        else:
            path_string = "".join(path)

        return (
            f"{self.entry[0]},{self.entry[1]}\n"
            f"{self.exit[0]},{self.exit[1]}\n"
            f"{path_string}\n"
        )


    def write_maze(
        self,
        path: list[str] | None
    ) -> None:
        """
        Write the hexadecimal maze and shortest path
        into the output file.
        """

        with open(self.maze.output_file, "w") as file:

            # Write maze walls in hexadecimal.
            for row in self.maze.maze:

                line = ""

                for cell in row:
                    line += format(cell, "X")

                file.write(line + "\n")

            # Separate maze data and solution.
            file.write("\n")

            file.write(self.format_path(path))


    def interactive_display(self, path) -> None:
        """
        Display the maze in the terminal and allow
        the user to show or hide the shortest path.
        """

        show_path = False

        while True:

            print("\n===== MAZE =====\n")

            self.display_solution(path, show_path)

            print("\n1. Show shortest path")
            print("2. Hide shortest path")
            print("0. Exit")

            choice = input("\nEnter choice: ").strip()

            if choice == "1":

                show_path = True

            elif choice == "2":

                show_path = False

            elif choice == "0":

                break

            else:

                print("Invalid choice")


    def display_solution(
        self,
        path,
        show_path: bool = True
    ) -> None:
        """
        Display the maze with an optional shortest path.
        """

        path_cells = set()

        if show_path:
            path_cells = set(self.get_path_cells(path))

        for y in range(self.height):

            # Draw north walls.
            for x in range(self.width):

                if self.maze.maze[y][x] & 1:
                    print("+---", end="")
                else:
                    print("+   ", end="")

            print("+")

            # Draw cells and west walls.
            for x in range(self.width):

                if self.maze.maze[y][x] & 8:
                    print("|", end="")
                else:
                    print(" ", end="")

                cell = (x, y)

                if cell == self.entry:
                    print(" S ", end="")

                elif cell == self.exit:
                    print(" E ", end="")

                elif cell in self.pattern_cells:
                    print("###", end="")

                elif cell in path_cells:
                    print(" . ", end="")

                else:
                    print("   ", end="")

            # Draw right boundary.
            if self.maze.maze[y][self.width - 1] & 2:
                print("|")
            else:
                print(" ")

        # Draw bottom boundary.
        for x in range(self.width):

            if self.maze.maze[self.height - 1][x] & 4:
                print("+---", end="")
            else:
                print("+   ", end="")

        print("+")