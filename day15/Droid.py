from __future__ import annotations
from IntCode.v3 import IntCodeComputer
from day10.Vector2D import Vector2D
from dataclasses import dataclass
from enum import Enum
from collections import deque
from math import inf
from functools import reduce
from itertools import accumulate
from typing import Self, Final, Iterable

class Direction(Enum):
    NORTH = (1, Vector2D(0, 1))
    SOUTH = (2, Vector2D(0, -1))
    WEST  = (3, Vector2D(-1, 0))
    EAST  = (4, Vector2D(1, 0))

    def __new__(cls, cmd: int, vector: Vector2D) -> Self:
        obj = object.__new__(cls)
        obj._value_ = cmd
        obj.vector = vector
        return obj

    @classmethod
    def from_vector(cls, vector: Vector2D) -> Self | None:
        for direction in cls:
            if direction.vector == vector:
                return direction
        return None

    @property
    def opposite(self) -> Direction:
        return Direction.from_vector(-self.vector)


class Location(Enum):
    WALL      = (0, '#', False)
    OPEN      = (1, '.', True)
    O2_SYSTEM = (2, 'x', True)

    def __new__(cls, status: int, item: str, is_movable: bool) -> Self:
        obj = object.__new__(cls)
        obj._value_ = status
        obj.item = item
        obj.is_movable = is_movable
        return obj


@dataclass(frozen=True)
class Path:
    steps: tuple[Direction, ...]

    @classmethod
    def empty(cls) -> Path:
        return cls(tuple())

    @classmethod
    def of(cls, steps: Direction | Iterable[Direction]) -> Path:
        if isinstance(steps, Direction):
            return cls((steps,))
        return cls(tuple(steps))

    @property
    def length(self) -> int:
        return len(self.steps)

    def __add__(self, other: Path) -> Path:
        steps = self.steps + other.steps
        return Path.of(steps).reduce()

    def add_step(self, step: Direction) -> Path:
        if self.steps and self.steps[-1] is step.opposite:
            return self.remove_step()
        return Path.of(self.steps + (step,))

    def remove_step(self) -> Path:
        return Path.of(self.steps[:-1])

    def reverse(self) -> Path:
        return Path.of(step.opposite for step in self.steps[::-1])

    def destination(self, origin: Vector2D = Vector2D.zero()) -> Vector2D:
        return reduce(lambda vec1, vec2: vec1 + vec2, map(lambda step: step.vector, self.steps), origin)

    def to_coordinate_sequence(self, origin: Vector2D = Vector2D.zero()) -> tuple[Vector2D, ...]:
        return tuple(accumulate(map(lambda step: step.vector, self.steps), initial=origin))[1:]

    def reduce(self) -> Path:
        steps: list[Direction] = list()
        coordinates = (Vector2D.zero(),) + self.to_coordinate_sequence()
        last_visited = {coord: step_num for step_num, coord in enumerate(coordinates)}
        curr_step_num = last_visited[coordinates[0]]
        while curr_step_num < len(self.steps):
            steps.append(self.steps[curr_step_num])
            curr_step_num = last_visited[coordinates[curr_step_num+1]]
        return Path.of(steps)


class Droid:
    origin: Final[Vector2D] = Vector2D.zero()

    def __init__(self) -> None:
        self._position: Vector2D = Droid.origin
        self._computer: IntCodeComputer = IntCodeComputer()
        self._computer.configure_settings(await_further_input=True)
        self._program: list[int] = list()
        self._map: dict[Vector2D, Location] = dict()
        self._paths: dict[Vector2D, Path] = dict()
        self._map_x_min: int = 0  # inclusive
        self._map_y_min: int = 0  # inclusive
        self._map_x_max: int = 1  # exclusive
        self._map_y_max: int = 1  # exclusive

    def load_program(self, program: list[int]) -> None:
        self._program = program
        self._computer.load_program(self._program)

    def restart(self) -> None:
        self._position = Droid.origin
        self._computer.reset()
        self._computer.load_program(self._program)
        self._map = dict()
        self._paths = dict()
        self._map_x_min = 0
        self._map_y_min = 0
        self._map_x_max = 1
        self._map_y_max = 1

    def bfs(self, max_depth: int = inf) -> None:
        queue: deque[tuple[Vector2D, Path]] = deque()
        queue.append((self._position, Path.empty()))
        path_to_start = Path.empty()
        while queue:
            position, path_from_start = queue.popleft()
            self._traverse(path_to_start + path_from_start)
            if self._position != position:  # encountered a Location.WALL
                path_from_start = path_from_start.remove_step()
            else:
                self._paths[position] = path_from_start
                for direction in Direction:
                    new_position = position + direction.vector
                    new_path_from_start = path_from_start.add_step(direction)
                    if new_position not in self._map and new_path_from_start.length <= max_depth:
                        queue.append((new_position, new_path_from_start))
            path_to_start = path_from_start.reverse()
        self._traverse(path_to_start)

    def get_position(self) -> Vector2D:
        return self._position

    def get_path_to(self, position: Vector2D) -> Path | None:
        return self._paths.get(position, None)

    def get_o2_system_position(self) -> Vector2D | None:
        for position, location in self._map.items():
            if location is Location.O2_SYSTEM:
                return position
        return None

    def get_max_path_length(self) -> int:
        return max(map(lambda path: path.length, self._paths.values()), default=0)

    def move_to(self, position: Vector2D) -> None:
        path = self.get_path_to(position)
        if path is not None:
            self._traverse(path)
            self._update_paths()

    def view_map(self) -> str:
        x_range, y_range = self._map_size()
        grid_map: list[list[str]] = [['#' for x in range(x_range)] for y in range(y_range)]
        for position, location in self._map.items():
            x, y = self._to_map_coords(position)
            grid_map[y][x] = location.item
        x0, y0 = self._to_map_coords(Droid.origin)
        grid_map[y0][x0] = 'o'
        grid_map = grid_map[::-1]
        return '\n'.join(' '.join(row) for row in grid_map)

    def _traverse(self, path: Path, num_steps: int | None = None) -> None:
        path = path.steps
        if num_steps is not None:
            path = path[:num_steps]
        for direction in path:
            self._move(direction)

    def _move(self, direction: Direction) -> None:
        new_position = self._position + direction.vector
        self._computer.put_input(direction.value)
        self._computer.run()
        status = self._computer.read_output().pop()
        self._update_map(new_position, Location(status))
        if Location(status).is_movable:
            self._position = new_position

    def _update_map(self, position: Vector2D, location: Location) -> None:
        if position in self._map:
            return
        self._map[position] = location
        x, y = position
        if x < self._map_x_min:
            self._map_x_min = x
        elif x >= self._map_x_max:
            self._map_x_max = x + 1
        if y < self._map_y_min:
            self._map_y_min = y
        elif y >= self._map_y_max:
            self._map_y_max = y + 1

    def _update_paths(self) -> None:
        offset = self.get_path_to(self._position)
        if offset is None or offset.length == 0:
            return
        offset = offset.reverse()
        for position, path in list(self._paths.items()):
            self._paths[position] = offset + path

    def _map_size(self) -> tuple[int, int]:
        return self._map_x_max - self._map_x_min, self._map_y_max - self._map_y_min

    def _to_map_coords(self, position: Vector2D) -> Vector2D:
        return position - Vector2D(self._map_x_min, self._map_y_min)