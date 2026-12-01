from __future__ import annotations
from day10.Vector2D import Vector2D
from enum import StrEnum

class Tile(StrEnum):
    WALL = '#'
    OPEN = '.'
    OOB  = ' '


class Maze:
    def __init__(self, gridmap: list[list[str]]) -> None:
        self._maze: list[list[str]] = list()
        self._portals: dict[Vector2D, Vector2D] = dict()
        self._parse_gridmap(gridmap)

    def _parse_gridmap(self, gridmap: list[list[str]]) -> None:
        x_bound = max(map(len, gridmap))
        for y, row in enumerate(gridmap):
            if len(row) < x_bound:
                gridmap[y] += [Tile.OOB] * (x_bound - len(row))
        self._maze = gridmap

    def view_map(self) -> str:
        return '\n'.join(' '.join(row) for row in self._maze)