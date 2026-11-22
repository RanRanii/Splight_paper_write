"""Construct the unique master with RK5..RK8=0; no data-path claim."""
import argparse
import hashlib
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_IMPL = Path('E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--implementation', type=Path, default=DEFAULT_IMPL)
    args = parser.parse_args()
    module = runpy.run_path(str(args.implementation))
    params = module['SplightParams'](rounds=14)

    def g(word):
        n = [int(x, 16) for x in f'{word:08X}']
        for j in (3, 7):
            n[j] = params.sbox[n[j]]
        n = n[1:] + n[:1]
        return int(''.join(f'{x:X}' for x in n), 16)

    a = g(0) ^ 8
    state5 = [a, g(a) ^ 5, g(0) ^ 6, g(0) ^ 7]
    state = state5.copy()
    backward = {5: [f'{v:08X}' for v in state]}
    for i in range(4, -1, -1):
        q, c, d, a = state
        state = [a, q ^ g(a) ^ (i & 31), c, d]
        backward[i] = [f'{v:08X}' for v in state]
    master = ''.join(f'{v:08X}' for v in state)
    keys = module['key_schedule'](master, params)
    keyhex = [''.join(f'{n:X}' for n in k) for k in keys]
    checks = {'RK5_to_RK8_zero': keyhex[5:9] == ['00000000'] * 4}
    for i in range(5):
        a, b, c, d = state
        state = [g(a) ^ b ^ i, c, d, a]
    checks['forward_reaches_KS5'] = state == state5
    report = {'study_date': '2026-11-22', 'result': 'PASS' if all(checks.values()) else 'FAIL',
              'master_key': master, 'KS5': backward[5], 'backward_states': backward,
              'roundkeys': keyhex, 'checks': checks,
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'implementation_sha256': hashlib.sha256(args.implementation.read_bytes()).hexdigest(),
              'scope': 'unique key for four consecutive zero roundkeys; no cluster compatibility or probability proof'}
    output = ROOT/'artifacts'/'sk'/'v01_20261122'
    output.mkdir(parents=True, exist_ok=True)
    (output/'zero_middle.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    assert all(checks.values())


if __name__ == '__main__':
    main()
