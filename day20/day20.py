from Pluto import Maze

if __name__ == "__main__":
    with open("day20_input.txt") as file:
        data = list(map(lambda line: list(line.rstrip()), file.readlines()))

    maze = Maze(data)
    print(f"Part 1: {maze.bfs()}")