from IntCode.v3 import IntCodeComputer

class Springdroid:
    def __init__(self) -> None:
        self._computer: IntCodeComputer = IntCodeComputer()
        self._program: list[int] = list()
        self._instructions: list[int] = list()
        self._output: int = 0

    def load_program(self, program: list[int]) -> None:
        self._program = program
        self._computer.load_program(self._program)

    def reset(self) -> None:
        self._computer.reset()
        self._computer.load_program(self._program)
        self._instructions = list()
        self._output = 0

    def input_instructions(self, instructions: str) -> None:
        self._instructions = Springdroid._parse_instructions(instructions)

    def run(self, *, print_output: bool = False) -> None:
        self._computer.put_input(self._instructions)
        self._computer.run()
        intcode_output = self._computer.read_output()
        self._output = intcode_output.pop()
        if print_output:
            print(Springdroid._parse_ascii_output(intcode_output))

    def get_output(self) -> int:
        return self._output

    @staticmethod
    def _parse_instructions(instructions: str) -> list[int]:
        return list(map(ord, list(instructions)))

    @staticmethod
    def _parse_ascii_output(output: list[int]) -> str:
        return ''.join(map(chr, output))