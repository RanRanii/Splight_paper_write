"""Recompute conditional Chapter 4 quantities; never execute an attack."""
import csv
import hashlib
import json
import math
import platform
from datetime import datetime, timezone
from fractions import Fraction as F
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts' / 'numerical'
COUNTS = {12: 1, 13: 2, 14: 0, 15: 2, 16: 4, 17: 0}
PATH_SUM = sum((F(n, 2**w) for w, n in COUNTS.items()), F(0))
R_SK = F(45518455, 2**36)
PB = {'SK': PATH_SUM**4 * R_SK, 'RK': F(1145, 2**66)}
assert PATH_SUM == F(5, 2**13)
assert PB['SK'] == F(28449034375, 2**88)


def log2(value):
    value = F(value)
    return math.log2(value.numerator) - math.log2(value.denominator)


def describe(value):
    value = F(value)
    return {'exact': str(value), 'log2': log2(value),
            'display_power_of_two': f'2^({log2(value):.2f})'}


def signal(mode, y):
    d = y * 2**(49 if mode == 'SK' else 32)
    pr = PB[mode] / 2**64
    return (F(d // 2) * (d // 2 - 1) if mode == 'SK' else F(d*d)) * pr


def minimum_structures(mode):
    # Exact integer search; ceil an entire structure, not a rounded exponent.
    low, high = 1, 2**(15 if mode == 'SK' else 32)
    assert signal(mode, high) >= 1
    while low < high:
        mid = (low + high) // 2
        if signal(mode, mid) >= 1:
            high = mid
        else:
            low = mid + 1
    assert signal(mode, low) >= 1
    assert low == 1 or signal(mode, low-1) < 1
    return low


def scenario(mode, label, y):
    d = y * 2**(49 if mode == 'SK' else 32)
    row = {'mode': mode, 'scenario': label, 'structures_y': y,
           'D': describe(d), 'total_queries': describe(d if mode == 'SK' else 4*d),
           'PB': describe(PB[mode]), 'PR': describe(PB[mode]/2**64),
           'mu': describe(signal(mode, y))}
    if mode == 'SK':
        b, n = 2**48, 2**64
        pairs = d * 2**47
        npre = pairs * (pairs-1) - d*b*(b-1)
        pf = F(b*((n-2)*b-2*(b-1)), (n-1)*(n-2)*(n-3))
        row.update(candidate_pairs=describe(pairs),
                   oriented_pre_candidates=describe(npre),
                   reference_mask_probability=describe(pf),
                   reference_quartets=describe(npre*pf),
                   pair_payload_bytes=describe(20*pairs),
                   ranking_success=None)
    else:
        snr = PB['RK'] * 2**64
        mu = float(signal(mode, y))
        normal = NormalDist()
        rank = normal.cdf((math.sqrt(mu*float(snr)) -
                           normal.inv_cdf(1-2**-20))/math.sqrt(float(snr)+1))
        row.update(pairs_per_group=describe(d*2**32),
                   pairs_both_groups=describe(d*2**33),
                   reference_quartets=describe(d*d*2**24),
                   reference_quartets_per_suffix=describe(F(d*d, 2**64)),
                   pair_payload_optimized_bytes=describe(d*2**38),
                   signature_evaluations_per_suffix=describe(4*d),
                   raw_records_bytes=describe(64*d),
                   SNR=describe(snr), normal_rank_approx=rank,
                   rho_assumed=2**-20)
    return row


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [scenario(mode, label, y)
            for mode, original_y in [('SK', 2**13), ('RK', 2**28)]
            for label, y in [('fixed_original_D', original_y),
                             ('minimum_integer_structures_mu_ge_1',
                              minimum_structures(mode))]]
    report = {
        'study_date': '2026-11-22',
        'generated_at_utc': datetime.now(timezone.utc).isoformat(),
        'python': platform.python_version(),
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'scope': 'conditional formula recomputation, not measured attack costs',
        'cluster_path_sum': describe(PATH_SUM),
        'sk_full_codebook_mu': describe(signal('SK', 2**15)),
        'rows': rows,
        'limitations': [
            'PB values inherit the declared clustering/Markov/key-average assumptions.',
            'SK collision counts use the random-permutation reference model.',
            'RK join counts use joint-uniform collision assumptions.',
            'Normal ranking uses rho=2^-20; discrete low-count error is unvalidated.',
            'Total time/storage and NG, NGamma, preimage costs remain unresolved.',
            'Full-codebook ceiling ignores held-out verification reservations.']}
    (OUT/'parameters.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    fields = ['mode', 'scenario', 'structures_y', 'log2_D', 'log2_total_queries',
              'mu', 'log2_reference_quartets', 'normal_rank_approx']
    with (OUT/'parameters.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(mode=row['mode'], scenario=row['scenario'],
                structures_y=row['structures_y'], log2_D=row['D']['log2'],
                log2_total_queries=row['total_queries']['log2'],
                mu=float(F(row['mu']['exact'])),
                log2_reference_quartets=row['reference_quartets']['log2'],
                normal_rank_approx=row.get('normal_rank_approx', '')))
    lines = ['# 新概率下的条件性参数复算', '',
             '运行日期：2026-11-22。脚本使用精确分数；下表指数四舍五入到两位小数。', '',
             '| 环境 | 口径 | 完整结构数 $y$ | 总查询量 | 信号期望 | 初步四元组期望 |',
             '|---|---|---:|---:|---:|---:|']
    for row in rows:
        label = '保留原数据量' if row['scenario']=='fixed_original_D' else '最少完整结构使期望不小于 1'
        lines.append(f"| {row['mode']} | {label} | {row['structures_y']} | "
                     f"$2^{{{row['total_queries']['log2']:.2f}}}$ | "
                     f"{float(F(row['mu']['exact'])):.6f} | "
                     f"$2^{{{row['reference_quartets']['log2']:.2f}}}$ |")
    lines += ['', '四元组数量是参考碰撞模型的期望，不能解释为实测结果。', '',
              'RK 正态排名模型复算（仍采用近似保留比例 $2^{-20}$，不是恢复成功率实测）：']
    for row in rows:
        if row['mode']=='RK':
            lines.append(f"- `{row['scenario']}`：{100*row['normal_rank_approx']:.2f}%。")
    lines += ['', '这些数值不确定联合候选数或原像恢复成本，也不证明优于穷举。', '']
    (OUT/'summary.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'result': 'PASS', 'rows': len(rows),
                      'output': str(OUT)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
