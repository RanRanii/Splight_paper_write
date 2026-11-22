"""Enumerate the two local S-box output-difference sets in RK extension."""
import argparse
import hashlib
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = 'E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--implementation', type=Path, default=Path(DEFAULT))
    args = parser.parse_args()
    implementation = runpy.run_path(str(args.implementation))
    sbox = implementation['SplightParams'](rounds=22).sbox
    sets = {}
    for delta in [2, 8]:
        histogram = {}
        for x in range(16):
            output = sbox[x] ^ sbox[x ^ delta]
            histogram[output] = histogram.get(output, 0) + 1
        sets[delta] = histogram
    eta2 = sorted(sets[8])
    eta6 = sorted(value ^ 0xA for value in sets[2])
    assert eta2 == [8, 9, 10, 11, 13, 15]
    assert eta6 == [2, 4, 8, 12]
    result = {'study_date': '2026-11-22', 'result': 'PASS', 'inputs_enumerated': 32,
              'eta2_hex': [f'{v:X}' for v in eta2],
              'eta6_hex': [f'{v:X}' for v in eta6],
              'ddt_rows': {f'{k:X}': {f'{v:X}': n for v, n in counts.items()}
                           for k, counts in sets.items()},
              'implementation_sha256': hashlib.sha256(args.implementation.read_bytes()).hexdigest(),
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'scope': 'local D_S(8) and D_S(2) XOR A supports only',
              'not_proved': 'all 24 pairs jointly realizable by four master keys'}
    target = ROOT/'artifacts'/'rk'/'eta_support.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print('PASS: eta2={8,9,A,B,D,F}; eta6={2,4,8,C}; 32 inputs enumerated.')


if __name__ == '__main__':
    main()
