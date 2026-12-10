"""PyVSC shapes legal distance/payload classes; independent seeded bit selection."""

import random

import vsc

from .coverage import EXPECTED_KEY


@vsc.randobj
class KeyTxn:
    def __init__(self):
        self.roll = vsc.rand_uint8_t()
        self.distance = vsc.rand_uint8_t()
        self.payload_roll = vsc.rand_uint8_t()
        self.data = vsc.rand_bit_t(8)

    @vsc.constraint
    def legal_c(self):
        self.roll < 100
        self.payload_roll < 100
        self.distance <= 32

    @vsc.constraint
    def shape_c(self):
        vsc.solve_order(self.roll, self.distance)
        vsc.solve_order(self.payload_roll, self.data)
        with vsc.if_then(self.roll < 40):
            self.distance == 0
        with vsc.else_if(self.roll < 65):
            self.distance == 1
        with vsc.else_if(self.roll < 80):
            self.distance.inside(vsc.rangelist((2, 4)))
        with vsc.else_if(self.roll < 95):
            self.distance.inside(vsc.rangelist((5, 31)))
        with vsc.else_then():
            self.distance == 32
        with vsc.if_then(self.payload_roll < 20):
            self.data == 0
        with vsc.else_if(self.payload_roll < 40):
            self.data == 255
        with vsc.else_then():
            self.data.inside(vsc.rangelist((1, 254)))


def stream(seed, steps):
    # Object-local state makes this independent of cocotb and earlier test draws.
    transaction = KeyTxn()
    transaction.set_randstate(vsc.RandState.mkFromSeed(seed))
    bit_rng = random.Random(seed)
    for index in range(steps):
        transaction.randomize()
        # Keep exactly one sample() call per draw, including distance zero.
        positions = bit_rng.sample(range(32), int(transaction.distance))
        mismatch_mask = 0
        for bit in positions:
            mismatch_mask |= 1 << bit
        key = EXPECTED_KEY ^ mismatch_mask
        data = int(transaction.data)
        rst_n = int((index + 1) % 1024 != 0)
        yield key, data, rst_n
