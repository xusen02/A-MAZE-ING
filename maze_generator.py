import random
from collections import deque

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
    def parse_coordinates(value) -> int:
        try:
            x, y = value.strip().strip("()").split(",")
            return int(x), int(y)
        except ValueError:
            raise ValueError(f"Invalid coordinate format: {value}")


    def __init__(self):
        config = self.read_config("config.txt")

        required = [
            "WIDTH",
            "HEIGHT",
            "ENTRY",
            "EXIT",
            "OUTPUT_FILE",
            "PERFECT",
            "SEED"
        ]

        for key in required:
            if key not in config:
                raise  ValueError(f"Missing {key}")

        try:
            self.width = int(config["WIDTH"])
            self.height = int(config["HEIGHT"])
        except:
            raise ValueError("'WIDTH' and 'HEIGHT' must be integers")

        if self.width <= 0 or self.height <= 0:
            raise ValueError("HEIGHT and WIDTH cannot be negative or 0")

        self.entry = self.parse_coordinates(config["ENTRY"])
        self.exit = self.parse_coordinates(config["EXIT"])
        
        for name, (x, y) in [
            ("ENTRY", self.entry),
            ("EXIT", self.exit)
        ]:
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError(f"{name} is outside the maze!")
        
        self.output_file = config["OUTPUT_FILE"]
        if config["PERFECT"].lower() not in ("true", "false"):
            raise ValueError("PERFECT only accpect true / false")
        self.perfect = config["PERFECT"].lower() == "true"
        
        try:
            self.seed = int(config["SEED"])
        except ValueError:
            raise ValueError("SEED must be integer")

        self.maze = []

        for y in range(self.height):
            row = []
            for x in range(self.width):
                row.append(15)
            self.maze.append(row)


class Generate(BluePrint):

    def __init__(self):
        super().__init__()
        self.rng = random.Random(self.seed)
        self.create_42()
        self.generate()
        if not self.perfect:
            self.add_loops()
        self.display()


    def generate(self) -> None:
        visited = [
            [False for x in range(self.width)]
            for y in range(self.height)
        ]
        stack = [(0, 0)]
        visited[0][0] = True

        directions = [
            (0, -1, 1, 4),  # North
            (1, 0, 2, 8),   # East
            (0, 1, 4, 1),   # South
            (-1, 0, 8, 2)   # West
        ]
        while stack:

            x, y = stack[-1]

            neighbours = []

            for dx, dy, wall, opposite in directions:

                nx = x + dx
                ny = y + dy

                if (0 <= nx < self.width and
                    0 <= ny < self.height and
                    not visited[ny][nx] and
                    (nx, ny) not in self.pattern_cells):

                    neighbours.append((nx, ny, wall, opposite))

            if neighbours:
                nx, ny, wall, opposite = self.rng.choice(neighbours)

                self.maze[y][x] &= ~wall
                self.maze[ny][nx] &= ~opposite

                visited[ny][nx] = True
                stack.append((nx, ny))

            else:
                stack.pop()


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

        start_x = (self.width - pattern_width) // 2
        start_y = (self.height - pattern_height) // 2

        if start_x < 0 or start_y < 0:
            raise ValueError("Maze is too small for 42")

        self.pattern_cells = set()

        for y in range(pattern_height):
            for x in range(pattern_width):

                if pattern_42[y][x] == "1":

                    cell_x = start_x + x
                    cell_y = start_y + y

                    self.pattern_cells.add((cell_x, cell_y))
                    self.maze[cell_y][cell_x] = 15

        for x, y in self.pattern_cells:
            assert self.maze[y][x] == 15

        
    def has_open_3x3(self):

        for y in range(self.height - 2):
            for x in range(self.width - 2):

                open_area = True

                for dy in range(3):
                    for dx in range(3):

                        cell_x = x + dx
                        cell_y = y + dy

                        if dx < 2:
                            if self.maze[cell_y][cell_x] & 2:
                                open_area = False

                        if dy < 2:
                            if self.maze[cell_y][cell_x] & 4:
                                open_area = False

                if open_area:
                    return True

        return False


    def add_loops(self) -> None:

        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.pattern_cells:
                    continue

                if x < self.width - 1:
                    neighbour = (x + 1, y)
                    if (neighbour not in self.pattern_cells and
                        self.rng.random() < 0.15):
                        self.maze[y][x] &= ~2
                        self.maze[y][x + 1] &= ~8

                if y < self.height - 1:
                    neighbour = (x, y + 1)
                    if (neighbour not in self.pattern_cells and
                        self.rng.random() < 0.15):
                        self.maze[y][x] &= ~4
                        self.maze[y + 1][x] &= ~1

    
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


class Solver(Generate):

    def solve(self) -> None:

        queue = deque([self.entry])

        visited = {self.entry}

        move = {}

        directions = [
            (0, -1, 1, "N"),  # North
            (1, 0, 2, "E"),   # East
            (0, 1, 4, "S"),   # South
            (-1, 0, 8, "W")   # West
        ]

        while queue:

            x, y = queue.popleft()

            if (x, y) == self.exit:
                break

            for dx, dy, wall, direction in directions:

                nx = x + dx
                ny = y + dy

                if not (0 <= nx < self.width and
                        0 <= ny < self.height):
                    continue

                if self.maze[y][x] & wall:
                    continue

                neighbour = (nx, ny)

                if neighbour not in visited:

                    visited.add(neighbour)
                    move[neighbour] = ((x, y), direction)

                    queue.append(neighbour)

        if self.exit not in visited:
            return None

        path = []
        current = self.exit

        while current != self.entry:

            previous, direction = move[current]

            path.append(direction)

            current = previous

        path.reverse()

        return path


    def format_path(self, path) -> str:

        if path is None:
            return "No path found"

        path_string = "".join(path)

        return (
            f"{self.entry[0]},{self.entry[1]}\n"
            f"{self.exit[0]},{self.exit[1]}\n"
            f"{path_string}\n"
        )


    def write_maze(self, path) -> None:
        with open(self.output_file, "w") as file:
            for row in self.maze:
                line = ""

                for cell in row:
                    line += format(cell, "X")

                file.write(line + "\n")
            
            file.write("\n")
            file.write(self.format_path(path))

    def check_connectivity(self) -> bool:

        queue = deque([self.entry])
        visited = {self.entry}

        directions = [
            (0, -1, 1),
            (1, 0, 2),
            (0, 1, 4),
            (-1, 0, 8)
        ]

        while queue:
            x, y = queue.popleft()

            for dx, dy, wall in directions:

                nx = x + dx
                ny = y + dy

                if not (0 <= nx < self.width and
                        0 <= ny < self.height):
                    continue

                if self.maze[y][x] & wall:
                    continue

                neighbour = (nx, ny)

                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append(neighbour)

        disconnected = []

        for y in range(self.height):
            for x in range(self.width):

                if (x, y) not in self.pattern_cells:

                    if (x, y) not in visited:
                        disconnected.append((x, y))

        print("Disconnected cells:", disconnected)

        for x, y in disconnected:

            print(f"\nCell ({x}, {y})")
            print("Wall value:", self.maze[y][x])

            print("North:", bool(self.maze[y][x] & 1))
            print("East:", bool(self.maze[y][x] & 2))
            print("South:", bool(self.maze[y][x] & 4))
            print("West:", bool(self.maze[y][x] & 8))

        return len(disconnected) == 0


if __name__ == "__main__":
    try:
        maze = Solver()
        print("Connected:", maze.check_connectivity())
        path = maze.solve()
        maze.write_maze(path)

    except (ValueError) as error:
        print(f"Error: {error}")

