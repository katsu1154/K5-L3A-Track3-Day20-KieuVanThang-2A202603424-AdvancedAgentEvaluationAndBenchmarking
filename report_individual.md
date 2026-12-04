# Report C-M1 — KieuVanThang-2A202603424

Frozen at `2026-12-04T11:22:15+07:00` · benchmark `tau2-bench-retail` @ `7c1e4b9a2f05` · harness `dac13471cfe4` (git, dirty=False)

## 0. Pre-flight
- Benchmark pin verified: **True** (tree `f41886b8be0205b2…`)
- Harness matches instructor release `3f9d2c61b8a0`: **True**
- Dependencies match requirements.lock: **True** (Python 3.14.10)
- Slice checksums: retail_dev_task_ids.json=True, bfcl_fallback_task_ids.json=True, reference_score.json=True
- Pilot (3 tasks, n=1, cap $2): problems = none
- Fallback to BFCL multi-turn: **False** — No fallback needed: longest simulator outage streak is 12.0 min and spend $0.00 <= $15.00.

## 1. Audit of the 60-trajectory calibration slice (Gate 1)
| audit_label | count | share |
|---|---|---|
| Valid | 38 | 0.6333 |
| Ambiguous-Instruction | 6 | 0.1 |
| Checker-Bug | 7 | 0.1167 |
| Simulator-Drift | 5 | 0.0833 |
| Env-Flake | 4 | 0.0667 |

Double audit (6 trajectories = 10 %): Cohen's κ = **0.3571**

| trajectory_id | primary_label | peer_label | final_label | rule |
|---|---|---|---|---|
| traj_010 | Valid | Ambiguous-Instruction | Ambiguous-Instruction | ambiguity-wins |
| traj_024 | Simulator-Drift | Simulator-Drift | Simulator-Drift | agree |
| traj_029 | Env-Flake | Simulator-Drift | Env-Flake | evidence-wins |
| traj_035 | Valid | Valid | Valid | agree |
| traj_040 | Ambiguous-Instruction | Ambiguous-Instruction | Ambiguous-Instruction | agree |
| traj_058 | Checker-Bug | Valid | Checker-Bug | evidence-wins |

Exclusion log (task level):

| id | reason | trajectories |
|---|---|---|
| retail_000 | Ambiguous-Instruction | traj_008 traj_040 traj_049 |
| retail_006 | Checker-Bug | traj_027 traj_032 |
| retail_007 | Ambiguous-Instruction | traj_010 |
| retail_011 | Ambiguous-Instruction | traj_033 traj_048 |
| retail_031 | Checker-Bug | traj_038 traj_046 traj_056 |

> TEAM NOTE: explain one Checker-Bug and one Simulator-Drift case in your own words (quote the trajectory).
- **Checker-Bug (`traj_027`, task `retail_006`, action `Exclude`):** The user explicitly requested an action on order `#W3100642`, but the task's `golden_actions` has no write action touching `#W3100642` (`no golden action on #W3100642 requested by the user`), making the golden answer itself invalid so the task must be excluded. (For comparison, `traj_018` on `retail_024` is a `Patch Checker` case where the legacy v0.2.4 projection checker gave `reward=1` despite strict replayed hash `9bfae13f5efc` disagreeing with golden hash `d0a724dc3b84`.)
- **Simulator-Drift (`traj_005`, task `retail_016`, action `Flag`):** In turn 0, the user simulator says `"You want to exchange the Yoga Mat from order #W4296482 ... The order number is #W2144641."` However, `get_user_details` for `mei_chen_2439` only contains `["#W6413900", "#W4296482"]`. When `get_order_details("#W2144641")` returns `"Error: order #W2144641 not found"`, the simulator insists `"I'm sure it's #W2144641."`, forcing the agent to `transfer_to_human_agents`. The failure is caused by the simulator hallucinating an unknown order ID rather than an agent defect.

## 2. OFAT gap attribution (Gate 2)
| run | harness | simulator | model | trials | passes | pass_1 | delta_passes | delta_pass_1 | attribution |
|---|---|---|---|---|---|---|---|---|---|
| Run 0 (Local) | team | local | team | 100 | 43 | 0.43 |  |  |  |
| Run 1 | ref | local | team | 100 | 67 | 0.67 | 24 | 0.24 | Δ_Harness |
| Run 2 | ref | ref | team | 100 | 74 | 0.74 | 7 | 0.07 | Δ_Simulator |
| Run 3 (Ref) | ref | ref | ref | 100 | 90 | 0.9 | 16 | 0.16 | Δ_Model |
| Gap (Run 3 - Run 0) |  |  |  | 100 |  |  | 47 | 0.47 |  |
| Reference (GV) |  |  |  | 100 | 90 | 0.9 |  |  |  |
| Replication residual (Ref - Run 3) |  |  |  | 100 |  |  | 0 | 0.0 |  |

![waterfall](reports/waterfall_gap.png)

Run 0 (Local) achieved pass^1=0.4300 (43/100) vs Run 3 (Ref) pass^1=0.9000 (90/100), a total gap of +47.00 pp (+47 passes). Factor attribution: Δ_Harness=+24 (+24.00 pp, 51.1% of gap); Δ_Simulator=+7 (+7.00 pp, 14.9% of gap); Δ_Model=+16 (+16.00 pp, 34.0% of gap). Harness is the largest contributor (|24| passes), so fixing Harness is priority #1. The replication residual vs GV reference (0.9000) is +0 passes (+0.00 pp).

## 3. Dev baseline (Gate 3)
Metadata: domain/SHA = `tau2-bench-retail`/`7c1e4b9a2f05`, N = 45, k = 4, n = 4, simulator = `usersim-ref-2026-08-20`, config = {'harness': 'team', 'simulator': 'ref', 'model': 'team'}

| metric | value | 95% CI |
|---|---|---|
| pass^1 | 0.4722 | Wilson [0.4006, 0.545] |
| pass^4 | 0.3333 | bootstrap [0.2, 0.4667] |

pass^j curve: j=1: 0.472, j=2: 0.415, j=3: 0.372, j=4: 0.333

| unit economics | value |
|---|---|
| attempts (incl. retries) / trials / solved | 190 / 180 / 85 |
| target-agent cost, all attempts (USD) | 1.3636 |
| **cost per solved task (USD)** | 0.0160 |
| **latency per solved task (s)** | 25.89 |
| P50 / P95 latency of solved trials (s) | 12.62 / 19.39 |
| eval overhead — user simulator (USD) | 1.0714 |

### 5-bucket failure breakdown
| rank | bucket | count | share | leverage | priority_score |
|---|---|---|---|---|---|
| 1 | Harness / Infra Error | 70 | 0.7368 | 0.9 | 0.6631 |
| 2 | Tool Schema / Arg Error | 9 | 0.0947 | 0.7 | 0.0663 |
| 3 | Policy / Reasoning Violation | 7 | 0.0737 | 0.6 | 0.0442 |
| 4 | Context / State Tracking Loss | 8 | 0.0842 | 0.4 | 0.0337 |
| 5 | Simulator / Ambiguity Breakdown | 1 | 0.0105 | 0.2 | 0.0021 |
| 6 | Other | 0 | 0.0 | 0.0 | 0.0 |

'Other' share = 0.0% (gate: ≤ 15 %). Top-2 for sprint N21: **Harness / Infra Error**, **Tool Schema / Arg Error**.

> TEAM NOTE: for each of the top-2 buckets, describe the concrete fix you will ship in N21 and the metric you expect to move.
1. **Harness / Infra Error (rank 1, 70 failures, 73.68% share):**
   - *Concrete fix in N21:* Fix tool-output truncation in `agent_harness` (preserve full JSON fields for `get_order_details` / `get_product_details` instead of `[truncated by harness]`) and improve rate-limit/timeout retry handling and turn-budget management.
   - *Expected metric movement:* Cut `Harness / Infra Error` share from `73.68%` to `< 10%`, which should raise `pass^1` from `0.4722` toward `~0.67+` (consistent with the `+24 pp` `Δ_Harness` observed in OFAT) and lift `pass^4` from `0.3333`.
2. **Tool Schema / Arg Error (rank 2, 9 failures, 9.47% share):**
   - *Concrete fix in N21:* Add strict argument pre-validation and actionable error-recovery hints in the harness tool-calling layer (e.g., checking `order_id` format, `address` schema keys, and `item_ids` / `new_item_ids` length parity) so the agent self-corrects instead of leaving failed write calls unrecovered.
   - *Expected metric movement:* Reduce unrecovered `Tool Schema / Arg Error` from `9.47%` to `< 2%`, improving `pass^1`, `pass^4`, and `cost_per_solved_task_usd` by avoiding wasted turns.

## 4. Frozen manifest (Gate 4)
- target model `acme-agent-8b-2026-10-01`, simulator `usersim-ref-2026-08-20`
- system prompt sha256 `d86a2784c728a8b6…`
- protocol k=4, n=4, hard budget cap N21–N23 = **$27.40**
