import re
from functools import reduce
from typing import Pattern, Callable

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
    def stack(x: int, n: int) -> int:
        return Shuffle.modulo(-x - 1)

    @staticmethod
    def inv_stack(x: int, n: int) -> int:
        return Shuffle.stack(x, n)

    @staticmethod
    def cut(x: int, n: int) -> int:
        return Shuffle.modulo(x - n)

    @staticmethod
    def inv_cut(x: int, n: int) -> int:
        return Shuffle.cut(x, -n)

    @staticmethod
    def increment(x: int, n: int) -> int:
        return Shuffle.modulo(x * n)

    @staticmethod
    def inv_increment(x: int, n: int) -> int:
        return Shuffle.increment(x, pow(n, -1, Shuffle.deck_size))

    @staticmethod
    def modulo(x: int) -> int:
        x %= Shuffle.deck_size
        if x < 0:
            x += Shuffle.deck_size
        return x

    @staticmethod
    def identity(x: int) -> int:
        return x

    @staticmethod
    def get_function(params: tuple[str, int]) -> Callable[[int], int]:
        action, n = params
        return lambda x: getattr(Shuffle, action)(x, n)

    @staticmethod
    def get_inv_function(params: tuple[str, int]) -> Callable[[int], int]:
        action, n = params
        return lambda x: getattr(Shuffle, "inv_" + action)(x, n)

    @staticmethod
    def compose(f: Callable[[int], int], g: Callable[[int], int]) -> Callable[[int], int]:
        return lambda x: f(g(x))

    @staticmethod
    def chain(*funcs: Callable[[int], int]) -> Callable[[int], int]:
        return reduce(Shuffle.compose, funcs, Shuffle.identity)

    @staticmethod
    def repeat(func: Callable[[int], int], num_repeats: int) -> Callable[[int], int]:
        return reduce(Shuffle.compose, (func for _ in range(num_repeats)), Shuffle.identity)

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
        return lambda x: Shuffle.chain(*actions[::-1])(x)

    @staticmethod
    def compile_inv_instructions(instructions: list[str]) -> Callable[[int], int]:
        actions = list(map(Shuffle.get_inv_function, map(Shuffle.parse_instruction, instructions)))
        return lambda x: Shuffle.chain(*actions)(x)