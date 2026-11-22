"""Archive existing local audit runs; no full key-recovery experiment."""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parents[1]
DEFAULT_IMPL = Path('E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['sk', 'rk'], required=True)
    parser.add_argument('--implementation', type=Path, default=DEFAULT_IMPL)
    args = parser.parse_args()
    if args.mode == 'sk' and args.implementation.resolve() != DEFAULT_IMPL.resolve():
        parser.error('The unchanged SK audit hardcodes its implementation path.')
    if not args.implementation.is_file():
        parser.error(f'Missing external implementation: {args.implementation}')
    script = REPO/'audit'/('sk10_execution_checks.py' if args.mode=='sk'
                          else 'rk18_extension_checks.py')
    command = [sys.executable, '-B', str(script)]
    if args.mode == 'rk':
        command += ['--implementation', str(args.implementation), '--trials', '1000']
    env = os.environ.copy()
    env['PYTHONUTF8'] = '1'
    start = time.perf_counter()
    result = subprocess.run(command, cwd=REPO, env=env, capture_output=True,
                            text=True, encoding='utf-8', timeout=180)
    elapsed = time.perf_counter()-start
    out = PACKAGE/'artifacts'/args.mode/'local_checks_20261122'
    out.mkdir(parents=True, exist_ok=True)
    (out/'stdout.txt').write_text(result.stdout, encoding='utf-8')
    (out/'stderr.txt').write_text(result.stderr, encoding='utf-8')
    inputs = [script, args.implementation, Path(__file__)]
    if args.mode=='sk':
        inputs.append(REPO/'audit'/'sk10_optimization_checks.py')
    notes = ['Local equation/structure checks only; no core-probability or attack validation.']
    if args.mode=='rk':
        notes += ['The audit prints an OLD PB=2^-56 ranking value; do not use it for new parameters.',
                  'The audit samples eta6 from D_S(2), not D_S(2) XOR A as in the manuscript.',
                  'It checks local support/equations, not final eta sets or joint master-key feasibility.']
    manifest = {'study_date': '2026-11-22',
                'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
                'command': command, 'cwd': str(REPO), 'exit_code': result.returncode,
                'wall_seconds': elapsed, 'python': sys.version,
                'platform': platform.platform(), 'machine': platform.machine(),
                'processor': platform.processor(),
                'seed': 20261027 if args.mode=='sk' else 20261023,
                'inputs': [{'path': str(p), 'sha256': digest(p)} for p in inputs],
                'notes': notes}
    (out/'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                    encoding='utf-8')
    print(json.dumps({'mode': args.mode, 'exit_code': result.returncode,
                      'wall_seconds': elapsed, 'output': str(out)}, ensure_ascii=False))
    raise SystemExit(result.returncode)


if __name__ == '__main__':
    main()
