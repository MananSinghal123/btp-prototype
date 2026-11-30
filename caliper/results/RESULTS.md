# MEVRES on Hyperledger Caliper: results

Local Hardhat node, Caliper 0.6.0, one worker. Three block-time settings: automining (one block per
transaction) at a fixed 50 TPS, a block every second at the maximum sustainable rate, and a block every
12 seconds, as on Ethereum, at 5 TPS. CPU is the sum over the Hardhat node process and, separately, the
Caliper processes that generate load; 100% is one fully used core. Memory could not be read by the monitor.
Throughput and CPU describe this machine only. Latency under 12-second blocks is set by the block time.
Dollar figures assume 10 gwei and $3000 per ETH.

## Caliper: fixed 50 TPS send rate, automining

| Round | Succeeded | Failed | Send rate (TPS) | Throughput (TPS) | Avg latency (s) | Max latency (s) | Node CPU avg / max (%) | Caliper CPU avg (%) |
|---|---|---|---|---|---|---|---|---|
| swap-unprotected | 300 | 0 | 50.2 | 50.1 | 0 | 0.02 | 5.0 / 11.1 | 24.4 |
| commit | 300 | 0 | 50.2 | 50.2 | 0 | 0.01 | 4.8 / 10.3 | 22.9 |
| report | 900 | 0 | 50.1 | 50 | 0 | 0.01 | 6.2 / 10.2 | 22.6 |
| settle | 300 | 0 | 50.2 | 50.1 | 0 | 0.02 | 8.0 / 17.0 | 20.0 |
| rebalance | 150 | 0 | 50.4 | 50.1 | 0.03 | 0.17 | 17.1 / 66.0 | 19.1 |

## Caliper: maximum sustained throughput, 1-second blocks

| Round | Succeeded | Failed | Send rate (TPS) | Throughput (TPS) | Avg latency (s) | Max latency (s) | Node CPU avg / max (%) | Caliper CPU avg (%) |
|---|---|---|---|---|---|---|---|---|
| max-swap-unprotected | 1500 | 0 | 112.2 | 106.6 | 0.58 | 1.11 | 14.6 / 33.6 | 32.5 |
| max-commit | 1500 | 0 | 120.4 | 111.6 | 0.57 | 1.12 | 14.8 / 30.4 | 31.0 |
| max-report | 4500 | 0 | 120.1 | 119.4 | 0.57 | 1.1 | 18.3 / 28.3 | 31.0 |
| max-settle | 1500 | 0 | 97.9 | 96.4 | 0.75 | 1.53 | 24.6 / 61.4 | 30.6 |
| max-rebalance | 750 | 0 | 130.1 | 105.2 | 1.35 | 2 | 41.2 / 95.9 | 24.8 |

## Caliper: Ethereum-like 12-second blocks, 5 TPS

| Round | Succeeded | Failed | Send rate (TPS) | Throughput (TPS) | Avg latency (s) | Max latency (s) | Node CPU avg / max (%) | Caliper CPU avg (%) |
|---|---|---|---|---|---|---|---|---|
| eth12-swap-unprotected | 60 | 0 | 5.1 | 2.6 | 6.07 | 11.91 | 0.8 / 6.1 | 17.6 |
| eth12-commit | 60 | 0 | 5.1 | 4.7 | 6.01 | 11.9 | 1.2 / 7.0 | 17.0 |
| eth12-report | 180 | 0 | 5 | 4.9 | 6.11 | 12.03 | 1.2 / 6.2 | 17.5 |
| eth12-settle | 60 | 0 | 5.1 | 4.7 | 6.19 | 12.1 | 1.4 / 14.6 | 17.1 |
| eth12-rebalance | 30 | 0 | 5.2 | 2.4 | 8.51 | 12.03 | 1.5 / 21.2 | 17.3 |

## Off-chain cryptography (prototype code, 2000 iterations per cell, Node v22.23.4)

| Committee n | Threshold t+1 | Operation | Mean (ms) | p95 (ms) | CPU per op (ms) |
|---|---|---|---|---|---|
| 5 | 3 | seal | 0.186 | 0.367 | 0.193 |
| 5 | 3 | combine | 0.003 | 0.005 | 0.005 |
| 5 | 3 | open | 0.056 | 0.078 | 0.068 |
| 5 | 3 | verify | 0.040 | 0.051 | 0.039 |
| 11 | 6 | seal | 0.172 | 0.251 | 0.175 |
| 11 | 6 | combine | 0.007 | 0.007 | 0.010 |
| 11 | 6 | open | 0.057 | 0.083 | 0.061 |
| 11 | 6 | verify | 0.033 | 0.041 | 0.032 |
| 21 | 11 | seal | 0.209 | 0.287 | 0.186 |
| 21 | 11 | combine | 0.021 | 0.024 | 0.022 |
| 21 | 11 | open | 0.053 | 0.073 | 0.051 |
| 21 | 11 | verify | 0.045 | 0.053 | 0.033 |
| 51 | 26 | seal | 0.353 | 0.536 | 0.298 |
| 51 | 26 | combine | 0.118 | 0.134 | 0.113 |
| 51 | 26 | open | 0.057 | 0.078 | 0.052 |
| 51 | 26 | verify | 0.035 | 0.047 | 0.033 |
| 101 | 51 | seal | 0.865 | 1.219 | 0.778 |
| 101 | 51 | combine | 0.469 | 0.525 | 0.468 |
| 101 | 51 | open | 0.053 | 0.066 | 0.049 |
| 101 | 51 | verify | 0.045 | 0.051 | 0.032 |

## Gas per transaction (latency run: 300 trades, 2 per epoch, 6 bidders)

| Transaction | Count | Mean gas | Min | Max | Cost | Outcomes |
|---|---|---|---|---|---|---|
| swap-unprotected | 300 | 51,055 | 50,804 | 102,141 | $1.53 | Swapped 300 |
| commit | 300 | 79,558 | 79,509 | 79,605 | $2.39 | Committed 300 |
| report | 900 | 78,516 | 75,655 | 92,767 | $2.36 | Reported 900 |
| settle | 300 | 119,721 | 109,416 | 163,869 | $3.59 | BundleChecked 300, Settled 300 |
| rebalance | 150 | 221,354 | 221,338 | 221,370 | $6.64 | Rebalanced 150 |

Per trade under MEVRES: commit + settle + (6 reports + rebalance) / 2 trades = **545,504 gas ($16.37)**, against **51,055 gas ($1.53)** for an unprotected swap: **10.7×**.

Capacity of a 30,000,000-gas block (the limit configured here): about **55 MEVRES trades** against **588 unprotected swaps**. On a real chain gas, not node CPU, sets this limit.

## Gas per trade by number of bidders and trades per epoch

Unprotected swap: 50,829 gas ($1.52).

| Bidders | Trades per epoch | Gas per trade | Cost | × swap |
|---|---|---|---|---|
| 2 | 1 | 588,444 | $17.65 | 11.6× |
| 2 | 2 | 382,681 | $11.48 | 7.5× |
| 2 | 10 | 219,814 | $6.59 | 4.3× |
| 2 | 50 | 185,536 | $5.57 | 3.7× |
| 6 | 1 | 986,435 | $29.59 | 19.4× |
| 6 | 2 | 595,970 | $17.88 | 11.7× |
| 6 | 10 | 269,859 | $8.10 | 5.3× |
| 6 | 50 | 204,646 | $6.14 | 4× |
| 12 | 1 | 1,583,559 | $47.51 | 31.2× |
| 12 | 2 | 894,521 | $26.84 | 17.6× |
| 12 | 10 | 344,922 | $10.35 | 6.8× |
| 12 | 50 | 233,325 | $7.00 | 4.6× |
| 24 | 1 | 2,777,203 | $83.32 | 54.6× |
| 24 | 2 | 1,508,297 | $45.25 | 29.7× |
| 24 | 10 | 495,058 | $14.85 | 9.7× |
| 24 | 50 | 290,629 | $8.72 | 5.7× |
| 32 | 1 | 3,573,095 | $107.19 | 70.3× |
| 32 | 2 | 1,926,291 | $57.79 | 37.9× |
| 32 | 10 | 595,154 | $17.85 | 11.7× |
| 32 | 50 | 328,845 | $9.87 | 6.5× |
