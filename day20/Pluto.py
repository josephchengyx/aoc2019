from __future__ import annotations
from day10.Vector2D import Vector2D
from day17.ASCII import Direction
from enum import StrEnum
from collections import deque

class Tile(StrEnum):
    WALL  = '#'
    OPEN  = '.'
    OOB   = ' '
    START = "AA"
    END   = "ZZ"

    @staticmethod
    def is_portal_name(tile: str) -> bool:
        return tile.isupper()

    @staticmethod
    def is_movable(tile: str) -> bool:
        return tile == Tile.OPEN


class Maze:
    def __init__(self, gridmap: list[list[str]]) -> None:
        self._maze: list[list[str]] = list()
        self._portal_positions: dict[Vector2D, Vector2D] = dict()
        self._start_position: Vector2D = Vector2D(0, 0)
        self._end_position: Vector2D = Vector2D(0, 0)
        self._parse_gridmap(gridmap)

    def _parse_gridmap(self, gridmap: list[list[str]]) -> None:
        # pad gridmap to have consistent len across all rows
        x_bound = max(map(len, gridmap))
        for y, row in enumerate(gridmap):
            if len(row) < x_bound:
                gridmap[y] += [Tile.OOB] * (x_bound - len(row))
        self._maze = gridmap

        # parse portal positions
        parsed: set[Vector2D] = set()
        portals: dict[str, list[Vector2D]] = dict()
        for y, row in enumerate(self._maze):
            for x, tile in enumerate(row):
                position = Vector2D(x, y)
                if not Tile.is_portal_name(tile) or position in parsed:
                    continue
                for direction in self._adjacent_directions(position):
                    neighbour_position = position + direction.vector
                    neighbour_tile = self._tile_at(neighbour_position)
                    if neighbour_tile == Tile.OPEN:
                        portal_position = neighbour_position
                        opposite_position = position + direction.opposite.vector
                        portal_name = self._tile_at(position) + self._tile_at(opposite_position)
                        if direction in {Direction.DOWN, Direction.RIGHT}:
                            portal_name = portal_name[::-1]
                        if portal_name not in portals:
                            portals[portal_name] = list()
                        portals[portal_name].append(portal_position)
                        parsed.update([position, neighbour_position, opposite_position])
        for portal_name, positions in portals.items():
            if portal_name == Tile.START:
                self._start_position = positions.pop()
            elif portal_name == Tile.END:
                self._end_position = positions.pop()
            else:
                assert len(positions) == 2
                position1, position2 = positions
                self._portal_positions[position1] = position2
                self._portal_positions[position2] = position1

    @property
    def _x_bound(self) -> int:
        return len(self._maze[0])

    @property
    def _y_bound(self) -> int:
        return len(self._maze)

    def _is_in_bounds(self, point: Vector2D) -> bool:
        return 0 <= point.x < self._x_bound and 0 <= point.y < self._y_bound

    def _tile_at(self, point: Vector2D) -> str:
        if not self._is_in_bounds(point):
            return Tile.OOB
        return self._maze[point.y][point.x]

    def _adjacent_directions(self, point: Vector2D) -> list[Direction]:
        return [direction for direction in Direction if self._is_in_bounds(point + direction.vector)]

    def _is_portal(self, point: Vector2D) -> bool:
        return point in self._portal_positions

    def _get_portal_destination(self, point: Vector2D) -> Vector2D | None:
        return self._portal_positions.get(point, None)

    def _get_movable_positions(self, point: Vector2D) -> list[Vector2D]:
        neighbours = [neighbour for direction in Direction
                      if Tile.is_movable(self._tile_at(neighbour := point + direction.vector))]
        if self._is_portal(point):
            neighbours.append(self._get_portal_destination(point))
        return neighbours

    def bfs(self) -> int:
        queue: deque[tuple[Vector2D, int]] = deque()
        visited: set[Vector2D] = set()
        queue.append((self._start_position, 0))
        while queue:
            position, steps = queue.popleft()
            visited.add(position)
            if position == self._end_position:
                return steps
            for next_position in self._get_movable_positions(position):
                if next_position not in visited:
                    queue.append((next_position, steps + 1))
        return -1  # not found

    def view_map(self) -> str:
        return '\n'.join(' '.join(row) for row in self._maze)