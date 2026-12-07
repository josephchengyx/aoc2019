import re
from functools import reduce
from typing import Final, Pattern, Callable

class Shuffle:
    deck_size: Final[int] = 10007
    instruction_re: Pattern = re.compile(
        r"(?P<stack>deal into new stack)" +
        r"|cut (?P<cut>-?\d+)" +
        r"|deal with increment (?P<increment>\d+)"
    )

    @staticmethod
    def stack(x: int, n: int) -> int:
        return -x

    @staticmethod
    def cut(x: int, n: int) -> int:
        return x - n

    @staticmethod
    def increment(x: int, n: int) -> int:
        return x * n

    @staticmethod
    def modulo(x: int) -> int:
        return x % Shuffle.deck_size

    @staticmethod
    def identity(x: int) -> int:
        return x

    @staticmethod
    def get_function(params: tuple[str, int]) -> Callable[[int], int]:
        action, n = params
        return lambda x: getattr(Shuffle, action)(x, n)

    @staticmethod
    def compose(f: Callable[[int], int], g: Callable[[int], int]) -> Callable[[int], int]:
        return lambda x: f(g(x))

    @staticmethod
    def chain(*funcs: Callable[[int], int]) -> Callable[[int], int]:
        return reduce(Shuffle.compose, funcs, Shuffle.identity)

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
    def compile_instructions(instructions: list[str]) -> Callable[[int], int]:
        actions = list(map(Shuffle.get_function, map(Shuffle.parse_instruction, instructions)))
        return lambda x: Shuffle.modulo(Shuffle.chain(*actions)(x))