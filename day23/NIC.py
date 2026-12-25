from __future__ import annotations
from IntCode.v3 import IntCodeComputer
from dataclasses import dataclass
from collections import deque
from typing import Final

@dataclass(frozen=True)
class Packet:
    address: int
    x: int
    y: int

    def __iter__(self):
        yield self.x
        yield self.y

    def set_address(self, address: int) -> Packet:
        return Packet(address, self.x, self.y)


class Computer:
    program: list[int]

    @staticmethod
    def set_program(program: list[int]):
        Computer.program = program

    def __init__(self, address: int, network: Network) -> None:
        self.address: Final[int] = address
        self._network: Network = network
        self._computer: IntCodeComputer = IntCodeComputer()
        self._queue: deque[Packet] = deque()

        self._computer.configure_settings(await_further_input=True)
        self._computer.load_program(Computer.program)
        self._computer.put_input(self.address)
        self._computer.run()

    def reset(self) -> None:
        self._computer.reset()
        self._computer.load_program(Computer.program)
        self._queue: list[Packet] = list()

    @property
    def queue_is_empty(self) -> bool:
        return not self._queue

    def read_queue(self) -> list[int]:
        if self._queue:
            packet = self._queue.popleft()
            return list(packet)
        else:
            return [-1]

    def receive_packet(self, packet: Packet) -> None:
        if packet.address == self.address:
            self._queue.append(packet)

    def run(self) -> None:
        self._computer.run()
        output = self._computer.read_output()
        if output:
            for i in range(0, len(output), 3):
                packet_out = Packet(*output[i:i+3])
                self._network.send_packet(packet_out, self.address)
        packet_in = self.read_queue()
        self._computer.put_input(packet_in)


class NAT:
    _idle_threshold: int = 2

    def __init__(self, network: Network) -> None:
        self.address: Final[int] = 255
        self._network: Network = network
        self._last_packet: Packet | None = None
        self._idle_turns: int = 0

    @property
    def last_packet(self) -> Packet | None:
        return self._last_packet

    def receive_packet(self, packet: Packet) -> None:
        if packet.address == self.address:
            self._last_packet = packet

    def run(self) -> None:
        if self._network.is_idle() and self._last_packet is not None:
            self._idle_turns += 1
        if self._idle_turns > NAT._idle_threshold:
            packet_out = self._last_packet.set_address(0)
            self._network.send_packet(packet_out, self.address)
            self._idle_turns = 0


class Network:
    _MAX_ITERS: Final[int] = 1_000

    def __init__(self, size: int) -> None:
        self._computers: list[Computer] = [Computer(address, self) for address in range(size)]
        self._nat: NAT = NAT(self)
        self._received_packets: set[int] = set()
        self._nat_packet_history: list[Packet] = list()

    @property
    def size(self) -> int:
        return len(self._computers)

    def send_packet(self, packet: Packet, origin: int) -> None:
        address = packet.address
        self._received_packets.add(address)
        if 0 <= address < self.size:
            self._computers[address].receive_packet(packet)
        elif address == self._nat.address:
            self._nat.receive_packet(packet)
        if origin == self._nat.address:
            self._nat_packet_history.append(packet)

    def is_idle(self) -> bool:
        return not self._received_packets and all(computer.queue_is_empty for computer in self._computers)

    def part1(self) -> int:
        for _ in range(Network._MAX_ITERS):
            self._received_packets = set()
            for computer in self._computers:
                computer.run()
            if self._nat.address in self._received_packets:
                return self._nat.last_packet.y
        return 0  # not found

    def part2(self) -> int:
        for _ in range(Network._MAX_ITERS):
            self._received_packets = set()
            for computer in self._computers:
                computer.run()
            self._nat.run()
            if len(self._nat_packet_history) > 2 and self._nat_packet_history[-2].y == self._nat_packet_history[-1].y:
                return self._nat_packet_history[-1].y
        return 0  # not found