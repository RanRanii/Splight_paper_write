# V-03-A / V-03-B：Projected Approximate Model Counting

- Status: COMPLETE_APPROXIMATE
- ApproxMC epsilon=0.2, delta per run=0.005
- Family-wise success-probability lower bound=0.9500
- Implementation SHA-256=5308c1fecff2646e096f7a273af11324513f065d9c48d5d74d14b4e6d9f79fa0

## V-03-A：domain sizes

| Domain | Approximate count | log2 estimate | PAC interval |
|---|---:|---:|---:|
| Omega_K^(0) | 41700634145107834391635548644048896 | 115.005625 | [104251585362769585979088871610122240/3, 250203804870647006349813291864293376/5] |
| Omega_K^(m) | 20769187434139310514121985316880384 | 114.000000 | [51922968585348276285304963292200960/3, 124615124604835863084731911901282304/5] |

## V-03-B：theta weights in the strengthened domain

| theta | Approximate key count | pi_m estimate | pi_m PAC interval | r_RK(theta) |
|---:|---:|---:|---:|---:|
| 0 | 2596148429267413814265248164610048 | 0.12500000 | [0.09025271, 0.17061611] | 337/4096 |
| 1 | 2596148429267413814265248164610048 | 0.12500000 | [0.09025271, 0.17061611] | 290/4096 |
| 2 | 2596148429267413814265248164610048 | 0.12500000 | [0.09025271, 0.17061611] | 279/4096 |
| 3 | 2596148429267413814265248164610048 | 0.12500000 | [0.09025271, 0.17061611] | 261/4096 |
| 8 | 2596148429267413814265248164610048 | 0.12500000 | [0.09025271, 0.17061611] | 337/4096 |
| 9 | 2596148429267413814265248164610048 | 0.12500000 | [0.09025271, 0.17061611] | 290/4096 |
| A | 2596148429267413814265248164610048 | 0.12500000 | [0.09025271, 0.17061611] | 279/4096 |
| B | 2596148429267413814265248164610048 | 0.12500000 | [0.09025271, 0.17061611] | 261/4096 |

Weighted local probability estimate: 1167/16384 = 0.0712280273438.
PAC interval: [35115/499712, 16441/227328].

## Interpretation limits

- These are PAC approximate projected counts, not exact #SAT counts.
- The theta weights assume uniform sampling over the strengthened key domain.
- The historical enc.py bytes were not recovered. The vendored source has a different file hash but passed behavioral replay against all 2,048 archived corrected-V03 witnesses, including all 16 S-box inputs at both key-schedule S-box positions; this is not byte-for-byte source identity.
- The local two-round probability table is reused; external-event-conditioned data uniformity and the complete four-path probability combination remain unproved.
- No paper chapter is modified by this run.
