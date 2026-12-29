
class MazeDisplay:

    COLORS = [
        "\033[97m",  # White
        "\033[96m",  # Cyan
        "\033[92m",  # Green
        "\033[93m",  # Yellow
        "\033[95m",  # Magenta
    ]

    RESET = "\033[0m"

    def __init__(self, maze, path, regenerate_callback):

        self.maze = maze
        self.path = path
        self.regenerate_callback = regenerate_callback

        self.show_path = False
        self.color_index = 0

        self.update_path_cells()

    def update_path_cells(self):

        from solver import Solver

        solver = Solver(self.maze)

        self.path_cells = set(
            solver.get_path_cells(self.path)
        )

    def clear_screen(self):

        print("\033[2J\033[H", end="")

    def display_maze(self):

        color = self.COLORS[self.color_index]

        print(color, end="")

        for y in range(self.maze.height):

            for x in range(self.maze.width):

                if self.maze.maze[y][x] & 1:
                    print("+━━━", end="")
                else:
                    print("+   ", end="")

            print("+")

            for x in range(self.maze.width):

                if self.maze.maze[y][x] & 8:
                    print("┃", end="")
                else:
                    print(" ", end="")

                cell = (x, y)

                if cell == self.maze.entry:
                    print(" S ", end="")

                elif cell == self.maze.exit:
                    print(" E ", end="")

                elif cell in self.maze.pattern_cells:
                    print(" ▣ ", end="")

                elif self.show_path and cell in self.path_cells:
                    print(" ◼ ", end="")

                else:
                    print("   ", end="")

            if self.maze.maze[y][self.maze.width - 1] & 2:
                print("┃")
            else:
                print(" ")

        for x in range(self.maze.width):

            if self.maze.maze[self.maze.height - 1][x] & 4:
                print("+━━━", end="")
            else:
                print("+   ", end="")

        print("+")

        print(self.RESET, end="")

    def display_menu(self):

        print("\n========== A-MAZE-ING ==========")

        print("1 - Generate a new maze")
        print("2 - Show / Hide shortest path")
        print("3 - Change wall colour")
        print("4 - Quit")

        print("===============================")

        print(f"Shortest path: {'ON' if self.show_path else 'OFF'}")
        print(f"Current colour: {self.color_index + 1}")

    def run(self):

        while True:

            self.clear_screen()

            self.display_maze()

            self.display_menu()

            choice = input("\nEnter your choice: ").strip().lower()

            if choice == "1":
                previous_path_state = self.show_path

                self.maze, self.path = (
                    self.regenerate_callback()
                )
                self.update_path_cells()

                self.show_path = previous_path_state

            elif choice == "2":

                self.show_path = not self.show_path

            elif choice == "3":

                self.color_index = (
                    self.color_index + 1
                ) % len(self.COLORS)


            elif choice == "4":

                print("\nExiting maze...")
                break

            else:

                print("\nInvalid choice.")
                input("Press Enter to continue...")
