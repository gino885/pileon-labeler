# Testing & evaluation: final summary (report-ready)

*Group 11, pile-on harassment labeler. Updated 2026-12-01: real-set numbers use the human-reviewed `data.csv` (260 rows) and Member A's per-row predictions (`results/predictions.csv`, recording of 2026-11-29). Labeler code unchanged since v4 (`2519c39`). Every number comes from a file listed in §10.*

**Status legend**
- **✅ verified:** recomputed or re-run by Member B.
- **◐ reported:** Member A's figure, checked arithmetically only.
- **⏳ future work.**

## 1. Data collection
- **Real development set (Member A).** 24 public Bluesky conversations, collected 2026-11-26/27.
  - Candidates came from the discovery script (search phrases such as "go say hi", "ratio", "this you"); targets were then chosen by hand. The set covers likely pile-ons on small accounts plus hard negatives.
  - Each target comes with a random sample (seed 0) of 10 replies/quotes.
  - API responses were recorded as fixtures. The threads were re-recorded on 2026-11-29 by a full live run; all current real-set numbers use that recording.
- **Synthetic stress set (Member B).** 54 hand-written scenarios (508 posts) covering 10 policy categories and 28 stress conditions.
  - A 16-scenario **held-out split was frozen on 2026-11-28 before v4 existed**, and every held-out run is logged.
  - All posts are synthetic, with no real accounts.

## 2. Composition
| | Real development set | Synthetic set |
|---|---|---|
| Conversations | 23 scored (5 pile-on, 18 not); 1 removed as uncertain | 54 (21 Yes, 26 No, 7 Uncertain); held-out 16 (6 Yes, 8 No, 2 Uncertain) |
| Posts | 260 scored = 23 targets + 237 replies/quotes (264 collected; 4 uncertain rows removed) | 508 (452 interactions) |
| Positives | 5 targets + 17 replies (8.5% of rows) | scenario level; 36 attacking replies in held-out pile-ons |
| Typical size | ~235–263 strangers per pile-on thread | median 7 interactions |

**260 rows are not 260 independent samples:** they are 23 conversations, and all 17 positive replies sit in the 5 pile-on threads.

## 3. Annotation and verification status
- **Real set: AI-drafted labels; 59 of 264 rows human-reviewed** (all targets, all drafted positives, borderline and hardest negatives). Review changes are in `data.csv`; drafts in `data_draft.csv`. Documented in `ANNOTATION.md` §3.
- **Synthetic set: scenarios and intended labels written with AI assistance, not yet reviewed.**
- **Review sheets (no model predictions in either):**
  - `results/member_a_annotation_review_queue.csv` (90 rows): all 20 positives, all 7 BORDERLINE rows, 22 criticism and 13 third-party rows, plus sampled negatives;
  - `results/synthetic_review_queue.csv` (54 scenarios, held-out first).
- **Done 2026-11-29: one human reviewer**, confirming or changing AI suggestions. Agreement with the AI draft: 92% of conversations, 83% of replies, 94% of scenarios; 8 of 59 real and 1 of 16 synthetic labels changed. This is not inter-annotator agreement. A blind four-model LLM cross-check gave Fleiss' κ 0.64 / 0.39 / 0.81 (`docs/model_annotation_agreement.md`). Workflow: `docs/member_a_annotation_review.md`.

## 4. Evaluation design
- **Development set:** per-label metrics from Member A's replay runs (v3, v4 NLI, v4 Claude).
  - Member B recomputed the draft-label numbers from their counts (115 checks, all pass), rescoped each label to the rows that can carry it, and added Wilson 95% CIs.
  - With the reviewed labels, v4 is scored from Member A's per-row predictions (`evaluation/score_reviewed_predictions.py`); v3 has no per-row predictions, so its range is deduced.
  - **Limitation: v4's thresholds and rules were tuned on this data**, and some regexes match the exact wording of v3's misses. Its results are in-sample.
- **Independent held-out:** Member B converted each synthetic scenario into v4's replay-fixture format and ran the **unmodified v4 labeler** (local NLI, default thresholds).
  - Scoring: scenario level via `potential-pile-on` on the target post, and reply level via `pile-on-reply` against reply labels derived only from Member B's post annotations. Uncertain gold is excluded and counted.
  - Same scenarios as the frozen baselines; no tuning after seeing results.
  - Member A's own `test_policy_labeler.py`, replaying the same fixtures, gives identical predictions.

## 5. Performance

> **Human-reviewed labels (2026-11-29 review, applied 2026-12-01).**
> - **The review:** one reviewer confirmed or changed AI-suggested labels for 59 real posts and 16 held-out scenarios. Real labels changed: 8 of 59 (t03 became a pile-on; t04 became uncertain and its 4 rows were removed; one reply became not-an-attack). Synthetic: 1 of 16 (S042 became No).
> - **Re-scored, held-out:** v4 0/6 and 0/9; hostile-lexicon baseline 6/6 and 4/9; volume baseline 5/6 and 9/9.
> - Draft-label results (264 rows): `results/old_2026-11-28_draft/` in Member A's repo and the earlier version of this file.

**Development set (real, in-sample, human-reviewed labels, 260 rows):**

| Version | Post precision | Post recall (95% CI) | Reply precision | Reply recall (95% CI) | Overall P / R | FP |
|---|---|---|---|---|---|---|
| v3 (historical, deduced) | 3/3 | 3/5 | 3–4/7 | 3–4/17 | – | 3–4 |
| **v4 local NLI (default)** ✅ | 3/3 | **3/5** (0.23–0.88) | 8/8 | **8/17** (0.26–0.69) | 1.00 / 0.50 | **0** |
| v4 Claude (opt-in, cached, earlier recording) ✅ | 4/4 | 4/5 (0.38–0.96) | 13/14 | 13/17 (0.53–0.90) | 0.94 / 0.77 | 1 |

- **Confusion matrices, eligible rows only:**
  - v4 NLI, target posts: TP 3, FP 0, FN 2, TN 18.
  - v4 NLI, replies: TP 8, FP 0, FN 9, TN 220.
  - Claude, replies: TP 13, FP 1, FN 4, TN 219.
- **Accuracy is not a headline:** labeling nothing scores 0.915 (v4: 0.958).
- **Claude is not like-for-like:** its answers were cached on an earlier recording of the threads and were not rerun on the 2026-11-29 recording.
- Sources: `results/review/reviewed_scores.json`, Member A's `results/metrics.json` and `results/llm/metrics_llm_reviewed.json`.

**Independent synthetic held-out (✅ run by Member B; reviewed labels: 15 decided scenarios, 6 pile-on, 9 not; S053 uncertain, excluded):**

| System | Pile-ons labeled | False alarms | Notes |
|---|---|---|---|
| **v4 local NLI** | **0/6** (95% CI 0.00–0.39) | **0/9** | 5 below the ≥10-interaction precheck; S008 sent to review (~6 attackers < 10). Replies: 0/36 and 0/85. |
| Hostile-lexicon baseline | 6/6 | 4/9 | fires on harsh criticism, single-account harassment, satire |
| Volume / distinct-author baselines | 5/6 | 9/9 | flag every busy thread |
| A2 prototype (`discovery.py`) | 1/6 | 0/9 | |
| v4 Claude | not run | | no cached answers; paid calls not authorized |

**Does v4 generalize to new scenarios?** Not to small swarms. By design it never labels a thread with fewer than 10 replies+quotes or ~10 attackers, and that excludes every independent pile-on we wrote. Its 0 false alarms on harsh criticism, single harassers and satire are a real strength. On unseen **large** swarms there is no evidence either way yet.

## 6. Main error patterns (details: `docs/independent_error_analysis.md`)
1. **Policy scope (held-out, ✅).** All 6 misses come from v4's precheck or attacker minimum. On dev, a pure dunk swarm (all "lol / 🤡") scores a 0% abuse share, because mockery only counts alongside direct attacks.
2. **Classifier (✅ component diagnostic).** v4's stage-2 classifier alone finds 20 of 43 directed attacks in held-out replies (precision 0.91).
   - It misses third-person mockery ("this man is a walking joke"), bare insults ("moron", "liar liar liar") and dismissals ("nobody cares, attention seeker").
3. **Real-data misses (✅ per-row, reviewed labels).**
   - v4 NLI misses 2 of 5 pile-on posts. Both went to human review (`backlash_review`), not "no label": t03, the heated political argument the review added, and t16, where criticism grew from about a third to about half of the sample between recordings.
   - v4 NLI misses 9 of 17 attacking replies: 4 sit under those two threads (a reply can only be labeled inside a labeled thread), and 5 inside labeled threads were classified as critique (4) or third-party (1): handle or name mockery, quote-dunks without an insult word, and sarcasm.
   - Claude (earlier recording) misses 1 pile-on post and 4 replies, with 1 false-positive reply.
4. **Near-misses on criticism (✅ text check).** 12 real negative replies match v4's hostile regexes (e.g. a reply calling the poster a "loser", a rude "shut up" about a food opinion). They stay unlabeled only because their threads are not pile-ons, so the 0 false positives depend on the thread gate.
5. **Strengths (◐ + ✅).** 0 errors on third-party targets, public-official backlash, viral threads and a brand complaint in the real set. On held-out: harsh criticism, single-account harassment and satire were correctly left unlabeled.

## 7. Limitations
- **Real set:**
  - n = 23 scored conversations with only 5 positives;
  - in-sample tuning, including rules written after seeing the misses and a public-figure allowlist containing a test-set MP;
  - AI-drafted labels; only 59 of 264 rows human-reviewed, by one reviewer;
  - candidates found with the labeler's own signals;
  - `review` routing is unscored;
  - the public-figure 50% rule is untested.
- **Synthetic set:**
  - AI-assisted labels, reviewed by one reviewer;
  - small scenarios that mostly fall outside v4's scope;
  - fixture defaults for metadata we do not have (follower counts, account ages, no hidden replies, no author history), listed in `evaluation/run_member_a_v4.py`;
  - the held-out split has now been used once for v4.
- **Neither set** tests v4 on unseen large real swarms. Detection accuracy does not show harm reduction, and none is claimed.

## 8. Computational efficiency (never mix these rows)
| Measurement | Setting | Result | Status |
|---|---|---|---|
| v3 replay | Member A, 264 rows | mean 0.76 s/row, 557 MB, 0 API calls | ◐ historical |
| v4 NLI replay | Member A, 260 rows | mean 0.71 s/row, p95 5.0 s, 1,374 NLI items, 979 MB, 0 API calls (replay) | ◐ |
| **Live API run, v4** | Member A, all rows, 2026-11-29 | median 0.51 s, mean 1.8 s, p95 12.0 s per post; 5.3 calls and ~240 KB per post; 1,374 NLI items; 605 MB | ◐ predictions identical to the v4 replay on every row (✅ checked). This run recorded the current fixtures. |
| v4 Claude | Member A | 0 API requests (answers served from cache) | **no cost measured** |
| v4 NLI on our held-out | Member B, Apple M5 Pro, MPS, replay | model load 3.0–4.4 s (14.9 s in a fresh process), 16 scenarios in 5.1 s (70 NLI items), peak RSS 784 MB, 0 API calls | ✅ |
| Copy-paste check scaling | Member B, offline, same machine | **quadratic** (measured growth exponent 2.0): 0.8 s at 100, 4.7 s at 250, 76 s at 1,000, 20 min at 4,000 stranger interactions (generated text, single core, per thread, before any NLI). Real reply text: 2.9 s for 232 replies. | ✅ |

The earlier 40-row live run (older code) is superseded by the full v4 live run above. Claude latency figures are cache lookups and must not be compared with local NLI inference; Claude's token cost is not measured.

## 9. Next steps
1. **Two-person review** of both queues; record κ and changes in ANNOTATION.md; re-score.
2. **Fresh real held-out set:** ≥10 conversations collected after 2026-11-27, including control-feed threads, annotated blind before v4 runs. This is the only way to test generalization on large swarms.
3. **Team decision on scope:** are 3–9-account swarms pile-ons? If yes, the precheck and `min_attackers_to_label` need redesign, evaluated on new data.
4. Let mockery count without a direct-attack quota when many strangers mock. Give the classifier third-person references to the poster and the poster's handle/display name.
5. ✅ Live cost run of v4 on all rows (done 2026-11-29). Still open: model init vs. inference separately, CPU vs. MPS, and Claude token cost (with authorization).
6. Replace pairwise copy-paste matching (e.g. MinHash) before running on viral threads.
7. **Intervention study** (`docs/intervention_study.md`): needed for any harm-reduction claim.

## 10. Sources
- **Real-data metrics:**
  - `member A/metrics.json` (v3);
  - `pileon-labeler/results/metrics.json`, `results/llm/metrics_llm_reviewed.json` and `results/live_cost/metrics.json` (v4, reviewed labels, 260 rows);
  - `results/review/reviewed_scores.json` (per-row scoring with CIs, `evaluation/score_reviewed_predictions.py`);
  - draft-label verification (264 rows, historical): `results/member_a_metrics_verification.json`, `results/review/rescored_with_reviewed_labels.json`.
- **Held-out run:** `results/member_a_v4/`, including `A_v4_nli_heldout_summary.json`, `*_traces.jsonl`, `heldout_comparison.json`, `stage2_diagnostic_heldout.json` and `copy_cluster_benchmark.json`.
- **Logs and frozen settings:** `results/metrics/heldout_eval_log.jsonl`, `results/metrics/frozen_thresholds.json`.
- **Figures:** `results/figures/`, including `heldout_v4_vs_baselines_reviewed.png`, `member_a_label_performance_reviewed.png` (reviewed labels, 260 rows; `member_a_label_performance.png` and `heldout_v4_vs_baselines.png` = original draft labels), `member_a_confusion_matrices.png`, `member_a_errors_by_case_type.png`, `member_a_class_balance.png` and `member_a_v4_copy_cluster_scaling.png`.
- **Detail:**
  - `docs/member_a_evaluation_audit.md`
  - `docs/independent_error_analysis.md`
  - `docs/evaluation_comparison.md`
  - `docs/member_a_annotation_review.md`
