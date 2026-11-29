from __future__ import annotations
from IntCode.v3 import IntCodeComputer
from typing import Final

class Beam:
    def __init__(self) -> None:
        self._computer = IntCodeComputer()
        self._program: list[int] = list()

    def load_program(self, program: list[int]) -> None:
        self._program = program
        self._computer.load_program(self._program)

    def _reset_computer(self) -> None:
        self._computer.reset()
        self._computer.load_program(self._program)

    def _check_position(self, x: int, y: int) -> int:
        self._computer.put_input([x, y])
        self._computer.run()
        status = self._computer.read_output().pop()
        self._reset_computer()
        return status

    def generate_map(self, map_size) -> BeamMap:
        gridmap = [[0 for x in range(map_size)] for y in range(map_size)]
        for y in range(map_size):
            for x in range(map_size):
                gridmap[y][x] = self._check_position(x, y)
        return BeamMap(gridmap)

    def find_nearest_enclosed_square(self, square_size: int, max_iters=1_000) -> tuple[int, int]:
        y_max = square_size
        x_min, y_min = y_max, 0
        for _ in range(max_iters):
            for _ in range(y_max):
                if self._check_position(x_min, y_max):
                    break
                x_min += 1
            if self._check_position(x_min, y_max):
                y_min = y_max - square_size + 1
                x_max = x_min + square_size - 1
                if self._check_position(x_max, y_min):
                    break
            else:
                x_min = y_max + 1
            y_max += 1
        return x_min, y_min


class BeamMap:
    _pixel_map: Final[list[str]] = ['.', '#', 'O']

    def __init__(self, gridmap) -> None:
        self._map: list[list[int]] = gridmap

    def __repr__(self) -> str:
        return '\n'.join(' '.join(BeamMap._pixel_map[point] for point in row) for row in self._map)

    def num_points_in_beam(self) -> int:
        return sum(map(sum, self._map))

    @staticmethod
    def coordinate_code(x: int, y: int) -> int:
        return 10_000 * x + y

    def mark_square_in_beam(self, closest_corner: tuple[int, int], square_size: int) -> None:
        x_min, y_min = closest_corner
        for y in range(y_min, y_min + square_size):
            for x in range(x_min, x_min + square_size):
                if self._map[y][x] == 1:
                    self._map[y][x] += 1

    def unmark_map(self) -> None:
        for y in range(len(self._map)):
            for x in range(len(self._map[y])):
                if self._map[y][x] == 2:
                    self._map[y][x] -= 1