"""Tile obstacles, collision checks, and enemy pathfinding."""

from heapq import heappop, heappush
import math

import arcade


GRID_SIZE = 40
MOVE_STEP_SIZE = 8


class BlockGrid:
    """Grid of solid cells used for movement, projectile collision, and routing."""

    def __init__(self, width, height, blocked_cells=()):
        self.width = width
        self.height = height
        self.columns = math.ceil(width / GRID_SIZE)
        self.rows = math.ceil(height / GRID_SIZE)
        self.blocked_cells = frozenset(blocked_cells)

    def cell_at(self, x, y):
        return int(x // GRID_SIZE), int(y // GRID_SIZE)

    def cell_center(self, cell):
        column, row = cell
        left, bottom, right, top = self.cell_bounds(cell)
        return (left + right) / 2, (bottom + top) / 2

    def cell_bounds(self, cell):
        column, row = cell
        left = column * GRID_SIZE
        bottom = row * GRID_SIZE
        return (
            left,
            bottom,
            min(left + GRID_SIZE, self.width),
            min(bottom + GRID_SIZE, self.height),
        )

    def draw(self):
        """Render solid cells as inset stone tiles without changing their hitbox."""
        for cell in sorted(self.blocked_cells):
            left, bottom, right, top = self.cell_bounds(cell)
            center_x = (left + right) / 2
            center_y = (bottom + top) / 2
            tile_width = right - left - 2
            tile_height = top - bottom - 2
            arcade.draw_rect_filled(
                arcade.XYWH(center_x, center_y, tile_width, tile_height),
                (72, 82, 101),
            )
            arcade.draw_rect_outline(
                arcade.XYWH(center_x, center_y, tile_width, tile_height),
                (151, 166, 188),
                border_width=2,
            )
            arcade.draw_rect_filled(
                arcade.XYWH(
                    center_x,
                    center_y + tile_height * 0.22,
                    tile_width * 0.56,
                    3,
                ),
                (105, 119, 143),
            )

    def collides_circle(self, x, y, radius):
        """Return whether a circle overlaps any solid cell."""
        min_column = max(0, int((x - radius) // GRID_SIZE))
        max_column = min(self.columns - 1, int((x + radius) // GRID_SIZE))
        min_row = max(0, int((y - radius) // GRID_SIZE))
        max_row = min(self.rows - 1, int((y + radius) // GRID_SIZE))

        for column in range(min_column, max_column + 1):
            for row in range(min_row, max_row + 1):
                cell = (column, row)
                if cell not in self.blocked_cells:
                    continue
                left, bottom, right, top = self.cell_bounds(cell)
                closest_x = max(left, min(x, right))
                closest_y = max(bottom, min(y, top))
                if (x - closest_x) ** 2 + (y - closest_y) ** 2 < radius**2:
                    return True
        return False

    def segment_hits_block(self, start_x, start_y, end_x, end_y, radius=0):
        """Sample a travel segment so fast projectiles cannot tunnel through cells."""
        distance = math.hypot(end_x - start_x, end_y - start_y)
        steps = max(1, math.ceil(distance / MOVE_STEP_SIZE))
        for index in range(1, steps + 1):
            fraction = index / steps
            x = start_x + (end_x - start_x) * fraction
            y = start_y + (end_y - start_y) * fraction
            if self.collides_circle(x, y, radius):
                return True
        return False

    def move_circle(self, x, y, delta_x, delta_y, radius):
        """Move in small axis-separated steps, sliding along solid blocks."""
        if not self.blocked_cells:
            return x + delta_x, y + delta_y

        steps = max(
            1,
            math.ceil(max(abs(delta_x), abs(delta_y)) / MOVE_STEP_SIZE),
        )
        step_x = delta_x / steps
        step_y = delta_y / steps
        for _ in range(steps):
            next_x = x + step_x
            if not self.collides_circle(next_x, y, radius):
                x = next_x
            next_y = y + step_y
            if not self.collides_circle(x, next_y, radius):
                y = next_y
        return x, y

    def find_path(self, start, target, radius):
        """Return walkable grid-center waypoints from start toward target."""
        if not self.blocked_cells:
            return ()

        start_cell = self._nearest_walkable_cell(self.cell_at(*start), radius)
        target_cell = self._nearest_walkable_cell(self.cell_at(*target), radius)
        if start_cell is None or target_cell is None:
            return ()
        if start_cell == target_cell:
            return ()

        frontier = []
        heappush(frontier, (0, start_cell))
        came_from = {start_cell: None}
        costs = {start_cell: 0}
        directions = (
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (-1, 1), (1, -1), (1, 1),
        )

        while frontier:
            _, current = heappop(frontier)
            if current == target_cell:
                break

            for dx, dy in directions:
                neighbor = current[0] + dx, current[1] + dy
                if not self._cell_is_walkable(neighbor, radius):
                    continue
                if dx and dy and (
                    not self._cell_is_walkable((current[0] + dx, current[1]), radius)
                    or not self._cell_is_walkable((current[0], current[1] + dy), radius)
                ):
                    continue

                next_cost = costs[current] + (math.sqrt(2) if dx and dy else 1)
                if next_cost >= costs.get(neighbor, math.inf):
                    continue
                costs[neighbor] = next_cost
                came_from[neighbor] = current
                heuristic = self._distance(neighbor, target_cell)
                heappush(frontier, (next_cost + heuristic, neighbor))

        if target_cell not in came_from:
            return ()

        path = []
        current = target_cell
        while current != start_cell:
            path.append(self.cell_center(current))
            current = came_from[current]
        path.reverse()
        return tuple(path)

    def _nearest_walkable_cell(self, origin, radius):
        if self._cell_is_walkable(origin, radius):
            return origin

        candidates = [
            (column, row)
            for column in range(self.columns)
            for row in range(self.rows)
            if self._cell_is_walkable((column, row), radius)
        ]
        return min(candidates, key=lambda cell: self._distance(cell, origin), default=None)

    def _cell_is_walkable(self, cell, radius):
        column, row = cell
        if not (0 <= column < self.columns and 0 <= row < self.rows):
            return False
        return not self.collides_circle(*self.cell_center(cell), radius)

    @staticmethod
    def _distance(first, second):
        return math.hypot(first[0] - second[0], first[1] - second[1])
