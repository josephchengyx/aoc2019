from Tractor import Beam, BeamMap

if __name__ == "__main__":
    with open("day19_input.txt") as file:
        data = list(map(int, file.read().split(',')))

    beam = Beam()
    beam.load_program(data)

    beam_map = beam.generate_map(50)
    print(f"Part 1: {beam_map.num_points_in_beam()}")

    closest_corner = beam.find_nearest_enclosed_square(100)
    print(f"Part 2: {BeamMap.coordinate_code(*closest_corner)}")