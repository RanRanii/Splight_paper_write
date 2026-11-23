"""Structural analysis of the fixed-difference key domain: constant/free nibbles."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_enum(limit):
    out = subprocess.run(
        [sys.executable, '-B', str(Path(__file__).with_name('v03_enumerate.py')),
         '--middle', '--max-solutions', str(limit), '--timeout-ms', '8000'],
        capture_output=True, text=True, encoding='utf-8')
    keys = []
    for line in out.stdout.splitlines():
        line = line.strip()
        if line.startswith('[') and '] ' in line and line[1:line.index(']')].isdigit():
            keys.append(line.split('] ', 1)[1].strip())
    return keys


def main():
    keys = run_enum(3000)
    n = len(keys)
    const, vary = [], []
    for j in range(32):
        vals = {k[j] for k in keys}
        (const if len(vals) == 1 else vary).append(j)
        print(f'nibble {j:2d}: {"CONST="+next(iter(vals)) if len(vals)==1 else str(len(vals))+" values"}')
    print('\nCONST nibbles:', const)
    print('VARYING nibbles:', vary)
    print('varying count:', len(vary))
    # theta distribution from sample (labeled)
    import runpy
    from v03_model import schedule_words, DELTA_K, NABLA_K, xor, hx
    theta = {}
    for k in keys:
        b = [int(c, 16) for c in k]
        kb = hx(xor(b, [int(c,16) for c in DELTA_K]))
        rk = schedule_words(k)[1]
        t = rk[10][1]
        theta[t] = theta.get(t, 0) + 1
    print('\ntheta sample distribution:', {f'{t:X}': c for t, c in sorted(theta.items())})


if __name__ == '__main__':
    main()
