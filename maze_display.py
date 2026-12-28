import pygame
from solver import Solver


class MazeDisplay:

    def __init__(self, maze, path, regenerate_callback=None):

        pygame.init()

        # Maze data
        self.maze = maze
        self.path = path

        self.regenerate_callback = regenerate_callback

        # Window settings
        self.screen_width = 1000
        self.screen_height = 800

        self.screen = pygame.display.set_mode(
            (self.screen_width, self.screen_height)
        )

        pygame.display.set_caption("A-Maze-ing")

        self.clock = pygame.time.Clock()

        # Fonts
        self.title_font = pygame.font.SysFont(
            "arial", 32, bold=True
        )

        self.font = pygame.font.SysFont(
            "arial", 18
        )

        # Colours
        self.background_color = (25, 28, 35)
        self.panel_color = (40, 44, 55)
        self.text_color = (255, 255, 255)

        self.entry_color = (46, 204, 113)
        self.exit_color = (231, 76, 60)
        self.path_color = (255, 215, 0)
        self.pattern_color = (100, 105, 120)

        # Available wall colours
        self.wall_colors = [
            (255, 255, 255),  # White
            (52, 152, 219),   # Blue
            (155, 89, 182),   # Purple
            (26, 188, 156),   # Turquoise
            (230, 126, 34),   # Orange
        ]

        self.color_index = 0
        self.wall_color = self.wall_colors[
            self.color_index
        ]

        # Interface state
        self.show_path = False
        self.running = True

        # Calculate maze dimensions
        self.calculate_layout()

        # Convert shortest path into coordinates
        self.update_path_cells()

        self.create_buttons()


    def calculate_layout(self) -> None:
        """
        Automatically calculate the cell size
        so the maze fits inside the window.
        """

        available_width = 900
        available_height = 580

        self.cell_size = min(
            available_width // self.maze.width,
            available_height // self.maze.height
        )

        self.maze_width = (
            self.maze.width * self.cell_size
        )

        self.maze_height = (
            self.maze.height * self.cell_size
        )

        # Centre the maze horizontally.
        self.start_x = (
            self.screen_width - self.maze_width
        ) // 2

        # Centre inside the maze display area.
        self.start_y = (
            100 + (580 - self.maze_height) // 2
        )


    def update_path_cells(self) -> None:
        """
        Convert the shortest path directions
        into ordered maze coordinates.
        """

        solver = Solver(self.maze)

        self.path_cells = solver.get_path_cells(
            self.path
        )


    def create_buttons(self) -> None:
        """
        Create the four buttons below the maze.
        """

        button_width = 180
        button_height = 50
        gap = 20

        total_width = (
            button_width * 4 + gap * 3
        )

        start_x = (
            self.screen_width - total_width
        ) // 2

        button_y = 715

        self.buttons = {
            "regen": pygame.Rect(
                start_x,
                button_y,
                button_width,
                button_height
            ),

            "path": pygame.Rect(
                start_x + (button_width + gap),
                button_y,
                button_width,
                button_height
            ),

            "color": pygame.Rect(
                start_x + 2 * (button_width + gap),
                button_y,
                button_width,
                button_height
            ),

            "quit": pygame.Rect(
                start_x + 3 * (button_width + gap),
                button_y,
                button_width,
                button_height
            )
        }


    def draw_title(self) -> None:
        """
        Draw the application title.
        """

        title = self.title_font.render(
            "A-MAZE-ING",
            True,
            self.text_color
        )

        title_rect = title.get_rect(
            center=(self.screen_width // 2, 45)
        )

        self.screen.blit(title, title_rect)


    def draw_maze(self) -> None:
        """
        Draw the maze using the wall bit values.

        N = 1
        E = 2
        S = 4
        W = 8
        """

        for y in range(self.maze.height):

            for x in range(self.maze.width):

                # Pixel position of this cell.
                px = self.start_x + x * self.cell_size
                py = self.start_y + y * self.cell_size

                cell = self.maze.maze[y][x]

                if (x, y) in self.maze.pattern_cells:

                    pygame.draw.rect(
                        self.screen,
                        self.pattern_color,
                        (
                            px,
                            py,
                            self.cell_size,
                            self.cell_size
                        )
                    )

                if cell & 1:

                    pygame.draw.line(
                        self.screen,
                        self.wall_color,
                        (px, py),
                        (px + self.cell_size, py),
                        2
                    )

                if cell & 2:

                    pygame.draw.line(
                        self.screen,
                        self.wall_color,
                        (px + self.cell_size, py),
                        (
                            px + self.cell_size,
                            py + self.cell_size
                        ),
                        2
                    )

                if cell & 4:

                    pygame.draw.line(
                        self.screen,
                        self.wall_color,
                        (px, py + self.cell_size),
                        (
                            px + self.cell_size,
                            py + self.cell_size
                        ),
                        2
                    )

                if cell & 8:

                    pygame.draw.line(
                        self.screen,
                        self.wall_color,
                        (px, py),
                        (px, py + self.cell_size),
                        2
                    )


    def get_cell_center(
        self,
        x: int,
        y: int
    ) -> tuple[int, int]:
        """
        Convert maze coordinates into
        Pygame screen coordinates.
        """

        center_x = (
            self.start_x
            + x * self.cell_size
            + self.cell_size // 2
        )

        center_y = (
            self.start_y
            + y * self.cell_size
            + self.cell_size // 2
        )

        return center_x, center_y


    def draw_path(self) -> None:
        """
        Draw the BFS shortest path as a line
        connecting the centre of each path cell.
        """

        if not self.show_path:
            return

        if len(self.path_cells) < 2:
            return

        points = []

        for x, y in self.path_cells:

            points.append(
                self.get_cell_center(x, y)
            )

        pygame.draw.lines(
            self.screen,
            self.path_color,
            False,
            points,
            max(2, self.cell_size // 5)
        )


    def draw_entry_exit(self) -> None:
        """
        Draw ENTRY in green and EXIT in red.
        """

        entry_x, entry_y = self.maze.entry
        exit_x, exit_y = self.maze.exit

        entry_center = self.get_cell_center(
            entry_x, entry_y
        )

        exit_center = self.get_cell_center(
            exit_x, exit_y
        )

        radius = max(3, self.cell_size // 3)

        # Entry
        pygame.draw.circle(
            self.screen,
            self.entry_color,
            entry_center,
            radius
        )

        # Exit
        pygame.draw.circle(
            self.screen,
            self.exit_color,
            exit_center,
            radius
        )


    def draw_button(
        self,
        rect,
        label,
        mouse_position,
        enabled=True
    ) -> None:
        """
        Draw a button with a hover effect.
        """

        if not enabled:
            color = (55, 58, 65)

        elif rect.collidepoint(mouse_position):
            color = (90, 110, 145)

        else:
            color = (65, 75, 95)

        pygame.draw.rect(
            self.screen,
            color,
            rect,
            border_radius=10
        )

        text = self.font.render(
            label,
            True,
            self.text_color
        )

        text_rect = text.get_rect(
            center=rect.center
        )

        self.screen.blit(text, text_rect)


    def draw_buttons(self) -> None:
        """
        Draw all buttons below the maze.
        """

        mouse_position = pygame.mouse.get_pos()

        self.draw_button(
            self.buttons["regen"],
            "1. Re-gen",
            mouse_position,
        )

        path_label = (
            "2. Hide Path"
            if self.show_path
            else "2. Show Path"
        )

        self.draw_button(
            self.buttons["path"],
            path_label,
            mouse_position
        )

        self.draw_button(
            self.buttons["color"],
            "3. Change Color",
            mouse_position
        )

        self.draw_button(
            self.buttons["quit"],
            "4. Quit",
            mouse_position
        )


    def change_color(self) -> None:
        """
        Cycle through the available wall colours.
        """

        self.color_index = (
            self.color_index + 1
        ) % len(self.wall_colors)

        self.wall_color = self.wall_colors[
            self.color_index
        ]


    def regenerate_maze(self) -> None:
        if self.regenerate_callback is None:
            print("Regeneration is not available.")
            return

        print("Generating new maze...")

        #Generate and solve the new maze.
        new_maze, new_path = self.regenerate_callback()

        #Replace the old maze and path.
        self.maze = new_maze
        self.path = new_path

        #Recalculate maze dimensions.
        self.calculate_layout()

        #Update the shortest path coordinates.
        self.update_path_cells()

        print("New maze generated successfully.")

        if self.path is None:
            print("No valid path found.")

        else:
            print(
                f"Shortest path: {len(self.path)} steps"
            )


    def handle_button(self, action) -> None:
        if action == "regen":
            
            self.regenerate_maze()

        elif action == "path":

            self.show_path = not self.show_path

        elif action == "color":

            self.change_color()

        elif action == "quit":

            self.running = False


    def handle_events(self) -> None:
        for event in pygame.event.get():

            # Close window using the X button.
            if event.type == pygame.QUIT:

                self.running = False

            # Mouse button clicks.
            elif event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    for action, rect in self.buttons.items():

                        if rect.collidepoint(event.pos):

                            self.handle_button(action)

            # Keyboard shortcuts.
            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_1:

                    self.handle_button("regen")

                elif event.key == pygame.K_2:

                    self.handle_button("path")

                elif event.key == pygame.K_3:

                    self.handle_button("color")

                elif event.key == pygame.K_4:

                    self.handle_button("quit")

                elif event.key == pygame.K_ESCAPE:

                    self.running = False


    def draw(self) -> None:
        """
        Draw the entire application window.
        """

        self.screen.fill(self.background_color)

        self.draw_title()

        self.draw_maze()

        self.draw_path()

        self.draw_entry_exit()

        self.draw_buttons()

        pygame.display.flip()


    def run(self) -> None:
        """
        Main Pygame event loop.
        """

        while self.running:

            self.handle_events()

            self.draw()

            # Limit to 60 frames per second.
            self.clock.tick(60)

        pygame.quit()