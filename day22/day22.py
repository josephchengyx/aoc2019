from Deck import Shuffle

def part1(instructions: list[str]) -> int:
    Shuffle.set_deck_size(10007)
    compiled_instruction = Shuffle.compile_instructions(instructions)
    return compiled_instruction(2019)

def part2(instructions: list[str]) -> int:
    Shuffle.set_deck_size(119315717514047)
    compiled_inv_instruction = Shuffle.compile_inv_instructions(instructions)
    compiled_inv_instruction = Shuffle.repeat(compiled_inv_instruction, 101741582076661)
    return compiled_inv_instruction(2020)

if __name__ == "__main__":
    with open("day22_input.txt") as file:
        data = list(map(str.strip, file.readlines()))

    print(f"Part 1: {part1(data)}")
    print(f"Part 2: {part2(data)}")