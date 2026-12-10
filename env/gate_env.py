"""Pin driver, monitor and independent contract scoreboard (guide §3 foundation)."""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

from .coverage import EXPECTED_KEY


class Driver:
    def __init__(self, dut):
        self.dut = dut

    def drive(self, key, data, rst_n):
        self.dut.key.value = key
        self.dut.data_in.value = data
        self.dut.rst_n.value = rst_n


class Monitor:
    def __init__(self, dut):
        self.dut = dut

    def pins(self):
        key = int(self.dut.key.value)
        data = int(self.dut.data_in.value)
        rst_n = int(self.dut.rst_n.value)
        unlocked = int(self.dut.unlocked.value)
        data_out = int(self.dut.data_out.value)
        count = int(self.dut.access_count.value)
        return key, data, rst_n, unlocked, data_out, count


class Scoreboard:
    def __init__(self):
        self.count = 0

    def combinational(self, pins):
        key, data, rst_n, unlocked, data_out, count = pins
        expected_grant = key == EXPECTED_KEY
        expected_data = data if expected_grant else 0
        assert unlocked == expected_grant, f"F1 key={key:#010x}: grant={unlocked}"
        assert data_out == expected_data, (
            f"F2 key={key:#010x}: data={data:#x}, out={data_out:#x}"
        )
        assert count == self.count, (
            f"F3/F4 synchronous pre-edge count={count}, expected={self.count}"
        )

    def edge(self, pins):
        key, data, rst_n, unlocked, data_out, count = pins
        # Provisional modulo-256 interpretation: SPEC does not define overflow.
        # Expected state depends on the supplied key, never the DUT's grant output.
        if not rst_n:
            self.count = 0
        else:
            expected_increment = int(key == EXPECTED_KEY)
            self.count = (self.count + expected_increment) % 256
        assert count == self.count, (
            f"F3/F4/F6 count={count}, expected={self.count}, reset={rst_n}"
        )


class GateEnv:
    def __init__(self, dut, coverage):
        self.dut = dut
        self.coverage = coverage
        self.driver = Driver(dut)
        self.monitor = Monitor(dut)
        self.scoreboard = Scoreboard()

    async def reset(self):
        self.driver.drive(0, 0, 0)
        cocotb.start_soon(Clock(self.dut.clk, 10, units='ns').start())
        await RisingEdge(self.dut.clk)
        await Timer(1, units='ns')
        self.scoreboard.edge(self.monitor.pins())
        # Startup reset deliberately does not contribute to coverage.

    async def step(self, key, data, rst_n=1):
        await FallingEdge(self.dut.clk)
        self.driver.drive(key, data, rst_n)
        await Timer(1, units='ns')
        pins = self.monitor.pins()
        self.scoreboard.combinational(pins)
        sampled_key, sampled_data, sampled_reset, _, _, _ = pins
        self.coverage.sample(
            sampled_key, sampled_data, self.scoreboard.count, sampled_reset
        )
        # Another same-half-cycle payload/key update is checked by subcycle().
        await RisingEdge(self.dut.clk)
        await Timer(1, units='ns')
        self.scoreboard.edge(self.monitor.pins())

    async def subcycle(self):
        await FallingEdge(self.dut.clk)
        transactions = [
            (EXPECTED_KEY, 0x96), (EXPECTED_KEY ^ 1, 0xFF), (EXPECTED_KEY, 0x69)
        ]
        for key, data in transactions:
            self.driver.drive(key, data, 0)
            await Timer(1, units='ns')
            self.scoreboard.combinational(self.monitor.pins())
        await RisingEdge(self.dut.clk)
        await Timer(1, units='ns')
        self.scoreboard.edge(self.monitor.pins())
