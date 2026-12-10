"""Final default-configuration contract tests; original smoke remains separate."""

import hashlib
import json
import os
from pathlib import Path

import cocotb

from env.coverage import Coverage, EXPECTED_KEY
from env.gate_env import GateEnv
from env.stimulus import stream


def output_dir():
    path = Path(os.environ.get('GATE_RUN_DIR', 'run_output'))
    path.mkdir(parents=True, exist_ok=True)
    return path


@cocotb.test(skip=os.environ.get('GATE_DIRECTED', '1') == '0')
async def test_contract_corners(dut):
    """F1–F6, P1–P3: deterministic comparator, payload, boundary and reset matrix."""
    cov = Coverage("directed")
    env = GateEnv(dut, cov)
    await env.reset()
    await env.subcycle()
    for bit in range(32):
        await env.step(EXPECTED_KEY ^ (1 << bit), 0xFF)
    for distance in (0, 1, 3, 8, 24, 32):
        for payload in (0, 255, 0x96):
            await env.step(EXPECTED_KEY ^ ((1 << distance) - 1), payload)
    for bit in range(8):
        for payload in (1 << bit, 255 ^ (1 << bit)):
            await env.step(EXPECTED_KEY, payload)
            await env.step(EXPECTED_KEY ^ 1, payload)
    # Reach each counter boundary intentionally, holding and incrementing there.
    await env.step(0, 0, 0)
    for count in range(256):
        if count in (0, 1, 2, 254, 255):
            await env.step(0, 0xFF)
        await env.step(EXPECTED_KEY, 0xA6)
    for nonzero in (False, True):
        for key in (0, EXPECTED_KEY):
            await env.step(0, 0, 0)
            if nonzero:
                await env.step(EXPECTED_KEY, 0xFF)
            await env.step(key, 0xFF, 0)
    report = cov.save(output_dir() / 'directed.json')
    dut._log.info(
        'directed coverage %d/90 in %d sampled edges', report['hit'], cov.samples
    )


@cocotb.test()
async def test_random_contract(dut):
    """F1–F4/F6, P1–P3: exactly STEPS prefix-stable constrained-random draws."""
    seed = int(os.environ.get('SEED', '0xC0FFEE'), 0)
    steps = int(os.environ.get('STEPS', '1024'))
    assert steps >= 0
    cov = Coverage("random")
    env = GateEnv(dut, cov)
    await env.reset()
    trace = []
    for key, data, rst_n in stream(seed, steps):
        trace.append([key, data, rst_n])
        await env.step(key, data, rst_n)
    out = output_dir()
    report = cov.save(out / 'random.json')
    encoded = json.dumps(trace, separators=(',', ':')).encode()
    checksum = hashlib.sha256(encoded).hexdigest()
    stimulus_report = {
        'seed': seed, 'steps': steps, 'sha256': checksum, 'transactions': trace
    }
    (out / 'stimulus.json').write_text(json.dumps(stimulus_report, indent=2) + '\n')
    dut._log.info(
        'random coverage %d/90; seed=%#x steps=%d trace=%s',
        report['hit'], seed, steps, checksum,
    )
