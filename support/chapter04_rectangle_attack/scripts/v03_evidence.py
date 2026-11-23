"""Shared evidence handling; SAT witnesses are checked against two schedules."""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import z3

from v03_model import check, hx, IMPL, _module, _params, DELTA_K, NABLA_K

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / 'artifacts/rk/v03_corrected_20261123'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, data):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def metadata():
    return {
        'study_date': '2026-11-23',
        'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
        'command_argv': sys.argv, 'python_version': sys.version,
        'z3_version': z3.get_version_string(), 'solver_seed': 20261122,
        'delta_K': DELTA_K, 'nabla_K': NABLA_K,
        'implementation': str(IMPL), 'implementation_sha256': sha(IMPL),
        'source_sha256': {p.name: sha(p) for p in sorted(
            Path(__file__).parent.glob('v03_*.py'))},
        'counted_object': 'tagged base master K; no division by four',
        'sampling': 'deterministic solver enumeration, not uniform sampling',
    }


def replay(master, middle=False, symbolic=None):
    checks, trajectories, masters = check(master)
    base_ok = all(v for k, v in checks.items() if not k.startswith('middle_'))
    middle_ok = all(v for k, v in checks.items() if k.startswith('middle_'))
    keys = [t[1] for t in trajectories]
    external = [_module['key_schedule'](k, _params) for k in masters]
    if keys != external:
        raise AssertionError('external 4 x 22 round-key replay mismatch')
    if not base_ok or (middle and not middle_ok):
        raise AssertionError('concrete domain predicate failed')
    if symbolic is not None:
        model, smt_keys, smt_states = symbolic
        for u in range(4):
            actual = [[model.eval(v, model_completion=True).as_long()
                       for v in row] for row in smt_keys[u]]
            if actual != keys[u]:
                raise AssertionError('SMT/concrete round-key mismatch')
            if smt_states is not None:
                for i in range(22):
                    actual = [[model.eval(v, model_completion=True).as_long()
                               for v in row] for row in smt_states[u][i]]
                    if actual != trajectories[u][0][i]:
                        raise AssertionError('SMT/concrete state mismatch')
    from v03_enumerate import project_joint, project_f
    return {
        'base_key': master, 'masters_abcd': masters, 'checks': checks,
        'in_base': base_ok, 'in_middle': middle_ok,
        'theta': f'{keys[0][10][1]:X}',
        'joint_projection': project_joint(keys),
        'ciphertext_projection': project_f(keys),
        'round_keys_abcd': [[hx(row) for row in track] for track in keys],
        'external_replay': 'PASS',
        'symbolic_replay': 'PASS' if symbolic is not None else 'not_requested',
    }


def key_from_model(model, base):
    return ''.join(f'{model.eval(v, model_completion=True).as_long():X}'
                   for v in base)


def prepare(directory):
    directory = Path(directory)
    if directory.exists() and any(directory.iterdir()):
        raise FileExistsError(f'Choose a new output directory: {directory}')
    directory.mkdir(parents=True, exist_ok=True)
    return directory
