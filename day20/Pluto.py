from __future__ import annotations
from day10.Vector2D import Vector2D
from day17.ASCII import Direction
from enum import StrEnum
from dataclasses import dataclass, field
from collections import deque
import heapq
from math import inf
from typing import Callable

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
    def is_start(tile: str) -> bool:
        return tile == Tile.START

    @staticmethod
    def is_end(tile: str) -> bool:
        return tile == Tile.END

    @staticmethod
    def is_movable(tile: str) -> bool:
        return tile == Tile.OPEN


@dataclass(frozen=True)
class Portal:
    name: str
    destination: Vector2D
    polarity: int

    @staticmethod
    def sgn(x: int) -> int:
        return (x > 0) - (x < 0)


class Maze:
    def __init__(self, gridmap: list[list[str]]) -> None:
        self._maze: list[list[str]] = list()
        self._portal_positions: dict[Vector2D, Portal] = dict()
        self._start_position: Vector2D = Vector2D(0, 0)
        self._end_position: Vector2D = Vector2D(0, 0)
        self._adjacency_list: dict[Vector2D, dict[Vector2D, int]] = dict()
        self._parse_gridmap(gridmap)
        self._precompute_paths()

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
                for direction in self._get_adjacent_directions(position):
                    neighbour_position = position + direction.vector
                    neighbour_tile = self._tile_at(neighbour_position)
                    if neighbour_tile != Tile.OPEN:
                        continue
                    portal_position = neighbour_position
                    opposite_position = position + direction.opposite.vector
                    portal_name = self._tile_at(position) + self._tile_at(opposite_position)
                    if direction in {Direction.DOWN, Direction.RIGHT}:
                        portal_name = portal_name[::-1]
                    if portal_name not in portals:
                        portals[portal_name] = list()
                    portals[portal_name].append(portal_position)
                    parsed.update([position, portal_position, opposite_position])
        for portal_name, positions in portals.items():
            if Tile.is_start(portal_name):
                self._start_position = positions.pop()
            elif Tile.is_end(portal_name):
                self._end_position = positions.pop()
            else:
                assert len(positions) == 2
                position1, position2 = positions
                distance1 = self._distance_from_nearest_bound(position1)
                distance2 = self._distance_from_nearest_bound(position2)
                polarity1 = Portal.sgn(distance1 - distance2)
                polarity2 = Portal.sgn(distance2 - distance1)
                self._portal_positions[position1] = Portal(portal_name, position2, polarity1)
                self._portal_positions[position2] = Portal(portal_name, position1, polarity2)

    @property
    def _x_bound(self) -> int:
        return len(self._maze[0])

    @property
    def _y_bound(self) -> int:
        return len(self._maze)

    def _is_in_bounds(self, point: Vector2D) -> bool:
        return 0 <= point.x < self._x_bound and 0 <= point.y < self._y_bound

    def _distance_from_nearest_bound(self, point: Vector2D) -> int:
        return min(point.x, point.y, self._x_bound - point.x, self._y_bound - point.y)

    @staticmethod
    def _manhattan_distance(point1: Vector2D, point2: Vector2D) -> int:
        return abs(point2.x - point1.x) + abs(point2.y - point1.y)

    def _tile_at(self, point: Vector2D) -> str:
        if not self._is_in_bounds(point):
            return Tile.OOB
        return self._maze[point.y][point.x]

    def _is_portal(self, point: Vector2D) -> bool:
        return point in self._portal_positions

    def _is_start(self, point: Vector2D) -> bool:
        return point == self._start_position

    def _is_end(self, point: Vector2D) -> bool:
        return point == self._end_position

    def _get_portal_destination(self, point: Vector2D) -> Vector2D | None:
        if not self._is_portal(point):
            return None
        return self._portal_positions[point].destination

    def _get_portal_polarity(self, point: Vector2D) -> int | None:
        if not self._is_portal(point):
            return None
        return self._portal_positions[point].polarity

    def _get_position_name(self, point: Vector2D) -> str | None:
        if self._is_portal(point):
            return self._portal_positions[point].name
        elif self._is_start(point):
            return str(Tile.START)
        elif self._is_end(point):
            return str(Tile.END)
        return None

    def _get_adjacent_directions(self, point: Vector2D) -> list[Direction]:
        return [direction for direction in Direction if self._is_in_bounds(point + direction.vector)]

    def _get_movable_positions(self, point: Vector2D) -> list[Vector2D]:
        return [neighbour for direction in Direction
                if Tile.is_movable(self._tile_at(neighbour := point + direction.vector))]

    def _bfs(self, start: Vector2D) -> dict[Vector2D, int]:
        paths: dict[Vector2D, int] = dict()
        queue: deque[tuple[Vector2D, int]] = deque()
        visited: set[Vector2D] = set()
        queue.append((start, 0))
        while queue:
            position, steps = queue.popleft()
            visited.add(position)
            if (self._is_portal(position) or self._is_start(position) or self._is_end(position)) and position != start:
                paths[position] = steps
                continue
            for next_position in self._get_movable_positions(position):
                if next_position not in visited:
                    queue.append((next_position, steps + 1))
        return paths

    def _precompute_paths(self) -> None:
        self._adjacency_list[self._start_position] = self._bfs(self._start_position)
        self._adjacency_list[self._end_position] = self._bfs(self._end_position)
        for portal_position in self._portal_positions:
            self._adjacency_list[portal_position] = self._bfs(portal_position)

    def _get_accessible_portals(self, position: Vector2D, depth: int, *, recursive: bool = False) \
            -> list[tuple[Vector2D, int, int]]:
        result = [(next_position, depth, distance)
                  for next_position, distance in self._adjacency_list.get(position, dict()).items()]
        if self._is_portal(position):
            if not recursive:
                result.append((self._get_portal_destination(position), depth, 1))
            elif (new_depth := depth + self._get_portal_polarity(position)) >= 0:
                result.append((self._get_portal_destination(position), new_depth, 1))
        return result

    def _get_accessible_recursive_portals(self, position: Vector2D, depth: int) -> list[tuple[Vector2D, int, int]]:
        result = [(next_position, depth, distance)
                  for next_position, distance in self._adjacency_list.get(position, dict()).items()]
        if self._is_portal(position) and (new_depth := depth + self._get_portal_polarity(position)) >= 0:
            result.append((self._get_portal_destination(position), new_depth, 1))
        return result

    def _heuristic(self, state: tuple[Vector2D, int]) -> int:
        position, depth = state
        return Maze._manhattan_distance(position, self._end_position) * (depth + 1)

    def _reconstruct_path(self, predecessors: dict[tuple[Vector2D, int], tuple[Vector2D, int]]) \
            -> list[tuple[str, int]]:
        path: list[tuple[str, int]] = list()
        curr_state = (self._end_position, 0)
        prev_state = predecessors[curr_state]
        path.append((self._get_position_name(self._end_position), 0))
        while curr_state != prev_state:
            prev_position, prev_depth = prev_state
            prev_name = self._get_position_name(prev_position)
            path.append((prev_name, prev_depth))
            curr_state, prev_state = prev_state, predecessors[prev_state]
        return path[::-1]

    @dataclass(order=True)
    class QueueItem:
        distance: int = field(compare=False)
        depth: int = field(compare=False)
        position: Vector2D = field(compare=False)
        priority: int

        @property
        def items(self) -> tuple[int, int, Vector2D]:
            return self.distance, self.depth, self.position

    def _shortest_paths_search(self, *, recursive: bool = False, heuristic: Callable[[tuple[Vector2D, int]], int]) \
            -> ShortestPathsResult:
        pqueue: list[Maze.QueueItem] = list()
        distances: dict[tuple[Vector2D, int], int] = dict()
        predecessors: dict[tuple[Vector2D, int], tuple[Vector2D, int]] = dict()

        initial_eval = 0 + heuristic((self._start_position, 0))
        heapq.heappush(pqueue, Maze.QueueItem(0, 0, self._start_position, initial_eval))
        distances[(self._start_position, 0)] = 0
        predecessors[(self._start_position, 0)] = (self._start_position, 0)

        while pqueue:
            distance, depth, position = heapq.heappop(pqueue).items
            if self._is_end(position) and depth == 0:
                return ShortestPathsResult(distances[(self._end_position, 0)], self._reconstruct_path(predecessors))
            neighbours = self._get_accessible_portals(position, depth, recursive=recursive)
            for next_position, next_depth, next_distance in neighbours:
                next_distance += distance
                if next_distance < distances.get((next_position, next_depth), inf):
                    distances[(next_position, next_depth)] = next_distance
                    predecessors[(next_position, next_depth)] = (position, depth)
                    next_eval = next_distance + heuristic((next_position, next_depth))
                    heapq.heappush(pqueue, Maze.QueueItem(next_distance, next_depth, next_position, next_eval))
        return ShortestPathsResult(0, list())  # not found

    def dijkstra(self, recursive: bool = False) -> ShortestPathsResult:
        return self._shortest_paths_search(recursive=recursive, heuristic=lambda _: 0)

    def a_star(self, recursive: bool = False) -> ShortestPathsResult:
        return self._shortest_paths_search(recursive=recursive, heuristic=self._heuristic)


@dataclass(frozen=True)
class ShortestPathsResult:
    distance: int
    path: list[tuple[str, int]]