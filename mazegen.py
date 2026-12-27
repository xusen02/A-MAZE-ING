import random


class BluePrint:
    @staticmethod
    def read_config(filename):
        config = {}

        with open(filename, "r") as file:
            for line in file:
                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                key, value = line.split("=", 1)
                config[key.strip()] = value.strip()

        return config

    @staticmethod
    def parse_coordinates(value) -> tuple[int, int]:
        try:
            x, y = value.strip().strip("()").split(",")
            return int(x), int(y)
        except ValueError:
            raise ValueError(f"Invalid coordinate format: {value}")

    def __init__(self, config_file: str) -> None:
        config = self.read_config(config_file)

        required = [
            "WIDTH", "HEIGHT", "ENTRY", "EXIT",
            "OUTPUT_FILE", "PERFECT", "SEED"
        ]

        for key in required:
            if key not in config:
                raise ValueError(f"Missing {key}")

        try:
            self.width = int(config["WIDTH"])
            self.height = int(config["HEIGHT"])
        except ValueError:
            raise ValueError("'WIDTH' and 'HEIGHT' must be integers")

        if self.width <= 0 or self.height <= 0:
            raise ValueError("HEIGHT and WIDTH cannot be negative or 0")

        self.entry = self.parse_coordinates(config["ENTRY"])
        self.exit = self.parse_coordinates(config["EXIT"])

        if self.entry == self.exit:
            raise ValueError("ENTRY and EXIT cannot be at the same coordinate")

        for name, (x, y) in [
            ("ENTRY", self.entry),
            ("EXIT", self.exit)
        ]:
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError(f"{name} is outside the maze!")

        self.output_file = config["OUTPUT_FILE"]

        if config["PERFECT"].lower() not in ("true", "false"):
            raise ValueError("PERFECT only accepts true / false")

        self.perfect = config["PERFECT"].lower() == "true"

        seed_value = config.get("SEED")

        if seed_value is None:
            self.seed = None
        else:
            try:
                self.seed = int(seed_value)
            except ValueError:
                raise ValueError("SEED must be an integer")

        self.maze = [
            [15 for _ in range(self.width)]
            for _ in range(self.height)
        ]


class Generate(BluePrint):

    def __init__(self, config_file: str):
        super().__init__(config_file)

        self.rng = random.Random(self.seed)

        self.create_42()
        self.generate()

        if not self.perfect:
            self.add_loops()

        self.validate_pattern_and_centre()


    def get_reachable_cells(self, start: tuple[int, int]) -> set:
        directions = [
            (0, -1),
            (1, 0),
            (0, 1),
            (-1, 0)
        ]

        visited = {start}
        stack = [start]

        while stack:
            x, y = stack.pop()

            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                neighbour = (nx, ny)

                if not (0 <= nx < self.width and 0 <= ny < self.height):
                    continue

                if neighbour in self.pattern_cells or neighbour in visited:
                    continue

                visited.add(neighbour)
                stack.append(neighbour)

        return visited

    def generate(self) -> None:
        if self.entry in self.pattern_cells:
            raise ValueError("ENTRY cannot be inside the 42 pattern")

        if self.exit in self.pattern_cells:
            raise ValueError("EXIT cannot be inside the 42 pattern")

        all_cells = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in self.pattern_cells
        }

        reachable = self.get_reachable_cells(self.entry)

        if self.exit not in reachable:
            raise ValueError(
                "Cannot generate a valid maze: ENTRY and EXIT "
                "are separated by the 42 pattern."
            )

        if reachable != all_cells:
            raise ValueError(
                "Cannot fully connect the maze: the 42 pattern "
                f"isolates {len(all_cells - reachable)} non-pattern cell(s)."
            )

        visited = [
            [False for _ in range(self.width)]
            for _ in range(self.height)
        ]

        start_x, start_y = self.entry

        stack = [self.entry]
        visited[start_y][start_x] = True

        directions = [
            (0, -1, 1, 4),
            (1, 0, 2, 8),
            (0, 1, 4, 1),
            (-1, 0, 8, 2)
        ]

        while stack:
            x, y = stack[-1]
            neighbours = []

            for dx, dy, wall, opposite in directions:
                nx, ny = x + dx, y + dy

                if not (0 <= nx < self.width and 0 <= ny < self.height):
                    continue

                if visited[ny][nx]:
                    continue

                if (nx, ny) in self.pattern_cells:
                    continue

                neighbours.append((nx, ny, wall, opposite))

            if neighbours:
                nx, ny, wall, opposite = self.rng.choice(neighbours)

                self.maze[y][x] &= ~wall
                self.maze[ny][nx] &= ~opposite

                visited[ny][nx] = True
                stack.append((nx, ny))
            else:
                stack.pop()

        visited_cells = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if visited[y][x]
        }

        if visited_cells != all_cells:
            raise RuntimeError("Maze generation failed")

    def create_42(self) -> None:
        pattern_42 = [
            "1010111",
            "1010001",
            "1110111",
            "0010100",
            "0010111",
        ]

        pattern_height = len(pattern_42)
        pattern_width = len(pattern_42[0])

        self.pattern_cells: set[tuple[int, int]] = set()

        # Small mazes cannot display the complete pattern.
        if (self.width < pattern_width or
                self.height < pattern_height):

            print("Error: Maze is too small to display 42.")
            return

        # Align the middle of the pattern with the maze centre.
        centre_x, centre_y = self.get_centre()

        start_x = centre_x - pattern_width // 2
        start_y = centre_y - pattern_height // 2

        # Find all cells belonging to the 42 pattern.
        pattern_cells = set()

        for y in range(pattern_height):
            for x in range(pattern_width):

                if pattern_42[y][x] == "1":
                    cell_x = start_x + x
                    cell_y = start_y + y

                    pattern_cells.add((cell_x, cell_y))

        # The centre must not belong to the closed pattern.
        if self.get_centre() in pattern_cells:
            raise ValueError(
                "The 42 pattern overlaps the maze centre."
            )

        # Entry and exit must remain playable cells.
        if self.entry in pattern_cells:
            raise ValueError(
                "ENTRY overlaps the 42 pattern."
            )

        if self.exit in pattern_cells:
            raise ValueError(
                "EXIT overlaps the 42 pattern."
            )

        # Save the pattern cells only after validation.
        self.pattern_cells = pattern_cells

        # Completely close every pattern cell.
        for x, y in self.pattern_cells:
            self.maze[y][x] = 15
    
    def get_degree(self, x: int, y: int) -> int:
        """Count the number of open passages around a cell."""

        directions = [
            (0, -1, 1),
            (1, 0, 2),
            (0, 1, 4),
            (-1, 0, 8)
        ]

        degree = 0

        for dx, dy, wall in directions:
            nx, ny = x + dx, y + dy

            if not (0 <= nx < self.width and
                    0 <= ny < self.height):
                continue

            if (nx, ny) in self.pattern_cells:
                continue

            if not (self.maze[y][x] & wall):
                degree += 1

        return degree

    def has_open_3x3(self) -> bool:
        """Check whether a fully open 3x3 area exists."""

        for y in range(self.height - 2):
            for x in range(self.width - 2):

                fully_open = True

                # Check horizontal passages.
                for row in range(y, y + 3):
                    for col in range(x, x + 2):
                        if self.maze[row][col] & 2:
                            fully_open = False
                            break

                    if not fully_open:
                        break

                if not fully_open:
                    continue

                # Check vertical passages.
                for row in range(y, y + 2):
                    for col in range(x, x + 3):
                        if self.maze[row][col] & 4:
                            fully_open = False
                            break

                    if not fully_open:
                        break

                if fully_open:
                    return True

        return False

    def try_open_wall(
        self,
        x: int,
        y: int,
        nx: int,
        ny: int,
        wall: int,
        opposite: int
    ) -> bool:
        """Open a shared wall if it does not create a 3x3 open area."""

        if self.maze[y][x] & wall == 0:
            return False

        # Open the wall on both neighbouring cells.
        self.maze[y][x] &= ~wall
        self.maze[ny][nx] &= ~opposite

        # Reject the change if it creates an open 3x3 area.
        if self.has_open_3x3():
            self.maze[y][x] |= wall
            self.maze[ny][nx] |= opposite
            return False

        return True

    def get_closed_neighbours(
        self,
        x: int,
        y: int
    ) -> list:
        """Find neighbouring cells separated by closed walls."""

        directions = [
            (0, -1, 1, 4),
            (1, 0, 2, 8),
            (0, 1, 4, 1),
            (-1, 0, 8, 2)
        ]

        neighbours = []

        for dx, dy, wall, opposite in directions:
            nx, ny = x + dx, y + dy

            if not (0 <= nx < self.width and
                    0 <= ny < self.height):
                continue

            if (nx, ny) in self.pattern_cells:
                continue

            if self.maze[y][x] & wall:
                neighbours.append(
                    (nx, ny, wall, opposite)
                )

        self.rng.shuffle(neighbours)

        return neighbours

    def get_centre(self) -> tuple[int, int]:
        return self.width // 2, self.height // 2

    def count_dead_ends(self) -> int:
        """Count cells with exactly one open passage."""

        dead_ends = 0

        for y in range(self.height):
            for x in range(self.width):

                if (x, y) in self.pattern_cells:
                    continue

                if self.get_degree(x, y) == 1:
                    dead_ends += 1

        return dead_ends

    def count_loops(self) -> int:
        """Calculate the number of independent cycles."""

        edges = 0
        vertices = 0

        for y in range(self.height):
            for x in range(self.width):

                if (x, y) in self.pattern_cells:
                    continue

                vertices += 1

                # Count each horizontal edge once.
                if x < self.width - 1:
                    if (self.maze[y][x] & 2) == 0:
                        edges += 1

                # Count each vertical edge once.
                if y < self.height - 1:
                    if (self.maze[y][x] & 4) == 0:
                        edges += 1

        # The maze is connected, so cycle rank = E - V + 1.
        return edges - vertices + 1


    def add_loops(self) -> None:
        """Create a connected playable maze with alternative routes."""

        # Stage 1: Important corridors.
        important_cells = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
            self.get_centre()
        ]

        for x, y in important_cells:

            if (x, y) in self.pattern_cells:
                raise ValueError(
                    "A required corner or centre corridor "
                    "overlaps with the 42 pattern."
                )

            while self.get_degree(x, y) < 2:

                neighbours = self.get_closed_neighbours(x, y)
                opened = False

                for nx, ny, wall, opposite in neighbours:

                    if self.try_open_wall(
                        x, y, nx, ny, wall, opposite
                    ):
                        opened = True
                        break

                if not opened:
                    raise ValueError(
                        f"Cannot create enough passages at ({x}, {y})."
                    )

        # Stage 2: Reduce dead ends.
        while True:

            dead_ends = []

            for y in range(self.height):
                for x in range(self.width):

                    if (x, y) in self.pattern_cells:
                        continue

                    if self.get_degree(x, y) == 1:
                        dead_ends.append((x, y))

            self.rng.shuffle(dead_ends)

            if not dead_ends:
                break

            changed = False

            for x, y in dead_ends:

                # Another connection may already have
                # removed this dead end.
                if self.get_degree(x, y) != 1:
                    continue

                neighbours = self.get_closed_neighbours(x, y)

                for nx, ny, wall, opposite in neighbours:

                    if self.try_open_wall(
                        x, y, nx, ny, wall, opposite
                    ):
                        changed = True
                        break

            # Stop if no valid wall can be opened.
            if not changed:
                break

        # Stage 3: Guarantee at least two independent loops.
        candidates = []

        for y in range(self.height):
            for x in range(self.width):

                if (x, y) in self.pattern_cells:
                    continue

                # Check right neighbour.
                if x + 1 < self.width:
                    if (x + 1, y) not in self.pattern_cells:
                        if self.maze[y][x] & 2:
                            candidates.append(
                                (x, y, x + 1, y, 2, 8)
                            )

                # Check bottom neighbour.
                if y + 1 < self.height:
                    if (x, y + 1) not in self.pattern_cells:
                        if self.maze[y][x] & 4:
                            candidates.append(
                                (x, y, x, y + 1, 4, 1)
                            )

        self.rng.shuffle(candidates)

        for x, y, nx, ny, wall, opposite in candidates:

            if self.count_loops() >= 2:
                break

            self.try_open_wall(
                x, y, nx, ny, wall, opposite
            )

        if self.count_loops() < 2:
            raise ValueError(
                "Cannot create at least two independent loops "
                "without violating the 3x3 restriction."
            )


    def display(self) -> None:
        for y in range(self.height):
            for x in range(self.width):
                if self.maze[y][x] & 1:
                    print("+---", end="")
                else:
                    print("+   ", end="")

            print("+")

            for x in range(self.width):
                if self.maze[y][x] & 8:
                    print("|", end="")
                else:
                    print(" ", end="")

                if (x, y) == self.entry:
                    print(" S ", end="")

                elif (x, y) == self.exit:
                    print(" E ", end="")

                elif (x, y) in self.pattern_cells:
                    print("###", end="")

                elif (x, y) == self.get_centre():
                    print(" C ", end="")

                else:
                    print("   ", end="")

            if self.maze[y][self.width - 1] & 2:
                print("|")
            else:
                print(" ")

        for x in range(self.width):
            if self.maze[self.height - 1][x] & 4:
                print("+---", end="")
            else:
                print("+   ", end="")

        print("+")

    def validate_pattern_and_centre(self) -> None:
        """Verify the 42 pattern and centre corridor."""

        # Check that every 42 cell is completely closed.
        for x, y in self.pattern_cells:

            if self.maze[y][x] != 15:
                raise RuntimeError(
                    f"42 pattern is damaged at ({x}, {y})."
                )

        centre = self.get_centre()
        centre_x, centre_y = centre

        # The centre cannot be part of the 42 pattern.
        if centre in self.pattern_cells:
            raise RuntimeError(
                "Maze centre is inside the 42 pattern."
            )

        centre_degree = self.get_degree(
            centre_x,
            centre_y
        )

        # Perfect maze: centre must be reachable.
        if centre_degree < 1:
            raise RuntimeError(
                f"Centre {centre} is inaccessible."
            )

        # Non-perfect maze: centre must be an open corridor.
        if not self.perfect and centre_degree < 2:
            raise RuntimeError(
                f"Centre {centre} has fewer than "
                "two open passages."
            )

    def check_requirements(self) -> None:
        """Print the 42 pattern and centre validation results."""

        centre_x, centre_y = self.get_centre()

        print("\n===== MAZE VALIDATION =====")

        print("Maze size:", self.width, "x", self.height)

        print("Perfect maze:", self.perfect)

        print("42 pattern cells:", len(self.pattern_cells))

        print(
            "42 completely closed:",
            all(
                self.maze[y][x] == 15
                for x, y in self.pattern_cells
            )
        )

        print("Centre:", self.get_centre())

        print(
            "Centre is not pattern:",
            self.get_centre() not in self.pattern_cells
        )

        print(
            "Centre degree:",
            self.get_degree(centre_x, centre_y)
        )

        print(
            "Centre reachable:",
            self.get_degree(centre_x, centre_y) >= 1
        )

        if not self.perfect:
            print("Independent loops:", self.count_loops())

            print("Dead ends:", self.count_dead_ends())

            print("3x3 open area:", self.has_open_3x3())

        print("===========================")