from Pluto import Maze

if __name__ == "__main__":
    with open("day20_input.txt") as file:
        data = list(map(lambda line: list(line.rstrip()), file.readlines()))

    maze = Maze(data)

    part1_shortest_path = maze.a_star(recursive=False)
    print(f"Part 1: {part1_shortest_path.distance}")

    part2_shortest_path = maze.a_star(recursive=True)
    print(f"Part 2: {part2_shortest_path.distance}")