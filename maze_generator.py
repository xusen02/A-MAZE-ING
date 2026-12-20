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
    def parse_coordinates(value):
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
            raise ValueError(
                "Have u seen any thing in real life have a"
                " negative or zero width / height?"
                )

        self.entry = self.parse_coordinates(config["ENTRY"])
        self.exit = self.parse_coordinates(config["EXIT"])    
        
        self.output_file = config["OUTPUT_FILE"]
        self.seed = int(config["SEED"])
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
        self.generate()
        self.display()

    def generate(self):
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
                    not visited[ny][nx]):

                    neighbours.append((nx, ny, wall, opposite))

            if neighbours:
                nx, ny, wall, opposite = self.rng.choice(neighbours)

                self.maze[y][x] &= ~wall
                self.maze[ny][nx] &= ~opposite

                visited[ny][nx] = True
                stack.append((nx, ny))

            else:
                stack.pop()
        
    
    def display(self):

        for y in range(self.height):

            # Print North walls
            for x in range(self.width):
                if self.maze[y][x] & 1:
                    print("+---", end="")
                else:
                    print("+   ", end="")

            print("+")

            # Print West walls and cell interior
            for x in range(self.width):

                if self.maze[y][x] & 8:
                    print("|", end="")
                else:
                    print(" ", end="")

                if (x, y) == self.entry:
                    print(" S ", end="")
                elif (x, y) == self.exit:
                    print(" E ", end="")
                else:
                    print("   ", end="")

            # Right boundary
            if self.maze[y][self.width - 1] & 2:
                print("|")
            else:
                print(" ")

        # Print bottom boundary
        for x in range(self.width):
            if self.maze[self.height - 1][x] & 4:
                print("+---", end="")
            else:
                print("+   ", end="")

        print("+")


class Solver(Generate):

    def solve(self):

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


    def format_path(self, path):

        if path is None:
            return "No path found"

        path_string = "".join(path)

        return (
            f"{self.entry[0]},{self.entry[1]}\n"
            f"{self.exit[0]},{self.exit[1]}\n"
            f"{path_string}\n"
        )


    def write_maze(self, path):
        with open(self.output_file, "w") as file:
            for row in self.maze:
                line = ""

                for cell in row:
                    line += format(cell, "X")

                file.write(line + "\n")
            
            file.write("\n")
            file.write(self.format_path(path))


maze = Solver()

path = maze.solve()

maze.write_maze(path)