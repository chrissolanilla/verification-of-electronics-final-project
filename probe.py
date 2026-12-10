"""Measure CRV distribution and test repeatability using separate processes."""
import argparse
from collections import Counter
import hashlib
import json
from env.stimulus import stream
from env.coverage import distance_class


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=lambda x: int(x, 0), default=0xC0FFEE)
    parser.add_argument('--steps', type=int, default=1024)
    parser.add_argument('--trace', action='store_true')
    args = parser.parse_args()
    trace = list(stream(args.seed, args.steps))
    encoded = json.dumps(trace, separators=(',', ':')).encode()
    result = {'seed': args.seed, 'steps': args.steps, 'sha256': hashlib.sha256(encoded).hexdigest(),
              'distance_classes': dict(Counter(distance_class(t[0]) for t in trace)),
              'payload_classes': dict(Counter('zero' if t[1] == 0 else 'ones' if t[1] == 255 else 'other' for t in trace))}
    if args.trace:
        result['transactions'] = trace
    print(json.dumps(result))


if __name__ == '__main__':
    main()
