from Springscript import Springdroid

if __name__ == "__main__":
    with open("day21_input.txt") as file:
        data = list(map(int, file.read().split(',')))

    springdroid = Springdroid()
    springdroid.load_program(data)

    with open("day21_part1_program.txt") as file:
        part1_instructions = ''.join(file.readlines())

    springdroid.input_instructions(part1_instructions)
    springdroid.run()
    part1_hull_damage = springdroid.get_output()
    print(f"Part 1: {part1_hull_damage}")

    with open("day21_part2_program.txt") as file:
        part2_instructions = ''.join(file.readlines())

    springdroid.reset()
    springdroid.input_instructions(part2_instructions)
    springdroid.run()
    part2_hull_damage = springdroid.get_output()
    print(f"Part 2: {part2_hull_damage}")