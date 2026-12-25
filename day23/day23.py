from NIC import Network, Computer

if __name__ == "__main__":
    with open("day23_input.txt") as file:
        data = list(map(int, file.read().split(',')))

    Computer.set_program(data)
    network = Network(50)
    print(f"Part 1: {network.part1()}")
    print(f"Part 2: {network.part2()}")