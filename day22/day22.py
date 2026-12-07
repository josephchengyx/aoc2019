from Deck import Shuffle

def part1(instructions: list[str]) -> int:
    compiled_instruction = Shuffle.compile_instructions(instructions)
    return compiled_instruction(2019)

if __name__ == "__main__":
    with open("day22_input.txt") as file:
        data = list(map(str.strip, file.readlines()))

    print(f"Part 1: {part1(data)}")