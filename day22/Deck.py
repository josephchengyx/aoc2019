import re
from numpy import array, eye, dot
from numpy.typing import NDArray
from functools import reduce
from typing import Pattern

class Shuffle:
    deck_size: int
    instruction_re: Pattern = re.compile(
        r"(?P<stack>deal into new stack)" +
        r"|cut (?P<cut>-?\d+)" +
        r"|deal with increment (?P<increment>\d+)"
    )

    @staticmethod
    def set_deck_size(size: int) -> None:
        Shuffle.deck_size = size

    @staticmethod
    def stack(n: int) -> NDArray[int]:
        # (-x - 1) mod deck_size
        return array([[-1, -1], [0, 1]], dtype=object)

    @staticmethod
    def cut(n: int) -> NDArray[int]:
        # (x - n) mod deck_size
        return array([[1, -n], [0, 1]], dtype=object)

    @staticmethod
    def increment(n: int) -> NDArray[int]:
        # (n * x) mod deck_size
        return array([[n, 0], [0, 1]], dtype=object)

    @staticmethod
    def inv_stack(n: int) -> NDArray[int]:
        return Shuffle.stack(n)

    @staticmethod
    def inv_cut(n: int) -> NDArray[int]:
        return Shuffle.cut(-n)

    @staticmethod
    def inv_increment(n: int) -> NDArray[int]:
        return Shuffle.increment(pow(n, -1, Shuffle.deck_size))

    @staticmethod
    def get_function(params: tuple[str, int]) -> NDArray[int]:
        action, n = params
        return getattr(Shuffle, action)(n)

    @staticmethod
    def get_inv_function(params: tuple[str, int]) -> NDArray[int]:
        action, n = params
        return getattr(Shuffle, "inv_" + action)(n)

    @staticmethod
    def compose(f: NDArray[int], g: NDArray[int]) -> NDArray[int]:
        return dot(f, g) % Shuffle.deck_size

    @staticmethod
    def chain(*funcs: NDArray[int]) -> NDArray[int]:
        return reduce(Shuffle.compose, funcs, eye(2, dtype=object))

    @staticmethod
    def repeat(func: NDArray[int], num_repeats: int) -> NDArray[int]:
        out = eye(2, dtype=object)
        while num_repeats > 0:
            if num_repeats % 2 == 1:
                out = Shuffle.compose(out, func)
            func = Shuffle.compose(func, func)
            num_repeats //= 2
        return out

    @staticmethod
    def parse_instruction(instruction: str) -> tuple[str, int]:
        match = Shuffle.instruction_re.fullmatch(instruction)
        action = str(match.lastgroup)
        if action == "stack":
            n = 0
        else:
            n = int(match.group(action))
        return action, n

    @staticmethod
    def compile_instructions(instructions: list[str]) -> NDArray[int]:
        actions = list(map(Shuffle.get_function, map(Shuffle.parse_instruction, instructions)))
        return Shuffle.chain(*actions[::-1])

    @staticmethod
    def compile_inv_instructions(instructions: list[str]) -> NDArray[int]:
        actions = list(map(Shuffle.get_inv_function, map(Shuffle.parse_instruction, instructions)))
        return Shuffle.chain(*actions)

    @staticmethod
    def apply(func: NDArray[int], x: int) -> int:
        return int(Shuffle.compose(func, array([x, 1], dtype=object))[0])