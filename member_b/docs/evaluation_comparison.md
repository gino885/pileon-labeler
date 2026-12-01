# Member A vs. Member B evaluations: how they fit together

*Updated 2026-11-28 for Member A's v4 (`pileon-labeler/`, commit `2519c39`).*

> **Update 2026-12-01:** the development-set rows below now use the human-reviewed `data.csv` (260 rows) and Member A's per-row predictions; the held-out table and §5 use the reviewed held-out labels (15 decided scenarios). Draft-label numbers (264 rows: v4 4/4 posts, 10/16 replies) are in `results/member_a_metrics_verification.json`. See `docs/final_evaluation_summary.md` §5.

The two evaluations answer **different questions** and must **never be merged into one headline number**. Member B's baseline results are not Member A's labeler performance. Member A's development-set numbers are not evidence of generalization.

| Aspect | Member A's real set (`member A/data.csv` = `pileon-labeler/data.csv`) | Member B's synthetic set (`data.csv`, `evaluation/`) |
|---|---|---|
| Data | 260 **real** public Bluesky posts scored (264 collected): 23 conversations, each 1 target + ~10 sampled replies | 508 **synthetic** posts in 54 hand-written scenarios |
| Unit | post URL; two labels (target / reply) | conversation scenario (primary); reply level (secondary) |
| Role | **development set**: v4 rules and thresholds were chosen on it | **independent stress test**: 16-scenario held-out split frozen before v4 existed |
| Typical case | ~235–263 strangers per positive thread | median 7 interactions per scenario |
| Ground truth | AI-drafted; 59 of 264 rows human-reviewed (1 reviewer); 4 uncertain rows removed | written with AI assistance; held-out reviewed (1 reviewer) |
| `review` class | none | explicit `Uncertain` gold; `review` predictions handled separately |
| Systems evaluated | v3, v4 NLI, v4 Claude (Member A's runs, replay) | **v4 NLI (run by Member B with the real labeler)**, 3 baselines, A2 prototype |

## 1. Results side by side (never pooled)

**Development set (Member A's real data; in-sample; human-reviewed labels, 260 rows; scored from per-row predictions):**

| Version | Post recall | Reply recall | Reply precision | Overall precision | Overall recall | FP |
|---|---|---|---|---|---|---|
| v3 (historical, deduced range) | 3/5 = 60% | 3–4/17 | 3–4/7 | – | – | 3–4 |
| **v4 local NLI** | 3/5 = 60% | 8/17 = 47% | 8/8 | 11/11 = 100% | 11/22 = 50% | 0 |
| v4 Claude (cached answers, earlier recording) | 4/5 = 80% | 13/17 = 76% | 13/14 | 17/18 = 94% | 17/22 = 77% | 1 |

Source: `results/review/reviewed_scores.json` (`evaluation/score_reviewed_predictions.py`). Overall = any label, all 260 rows.

**Independent synthetic held-out set (reviewed labels: 15 decided scenarios, 6 pile-on, 9 not; S053 Uncertain excluded; same scenarios for every system):**

| System | TP | FP | FN | TN | Recall | FPR |
|---|---|---|---|---|---|---|
| **Member A v4, local NLI (real labeler)** | 0 | 0 | 6 | 9 | **0/6** | **0/9** |
| Baseline: volume (tuned on dev) | 5 | 9 | 1 | 0 | 5/6 | 9/9 |
| Baseline: distinct authors | 5 | 9 | 1 | 0 | 5/6 | 9/9 |
| Baseline: hostile lexicon | 6 | 4 | 0 | 5 | 6/6 | 4/9 |
| A2 prototype (`discovery.py`, offline) | 1 | 0 | 5 | 9 | 1/6 | 0/9 |
| v4 Claude | not run | | | | | |

`review` counts as "no label" here: v4 sent S008 to review, and the A2 prototype sent S001. Sources: `results/member_a_v4/heldout_comparison_reviewed.json`, `results/figures/heldout_v4_vs_baselines_reviewed.png` (draft labels: `heldout_comparison.json`).
- **v4 Claude was not run on held-out.** That needs either Claude answers cached for these scenarios (none exist) or paid API calls, which were not authorized.
- **Reading the table:**
  - v4 is the most conservative system: it never fires on small threads, so no false alarms and no detections.
  - The hostile-lexicon baseline catches every small swarm but also fires on harsh criticism (S020), single-account harassment (S037), satire (S043) and S042 (relabeled No in review).
  - Neither result transfers to large real swarms.

## 2. Coverage: what each set tests that the other doesn't

| Member B category / stress tag | In Member A's real set? | v4 on Member B's held-out |
|---|---|---|
| Small swarms (3–9 accounts) | ✘ excluded by design | 5 of 6 pile-ons; all stopped at the ≥10 precheck |
| Public figure **pile-on** (positive) | ✘ rubric forbids it | S008: 60% abuse share, but ~6 attackers < 10, so sent to review |
| Third-person mockery of the poster | ~ a few quote-dunks | S011, S003: precheck; the classifier labels most of them critique, neutral or third-party |
| Sockpuppet-like accounts | ✘ | S052: precheck; account-age metadata not represented |
| C04 single-account harassment | ✘ | S037: TN (correct) |
| Harsh legitimate criticism | ✔ (critique replies) | S020, S028, S041: TN (correct) |
| Satire / friends' banter | ~ | S043: TN (correct) |
| Pure dunk swarm (only "lol / 🤡 / ratio") | ~ 4 dunk replies | dev S002: all 10 classified as mockery, abuse share counted as 0%, so not directed |
| @mention swarms, nested replies | ✘ 0 mentions | ✘ none in held-out (mentions are not interactions in v4's API calls) |
| Non-political positives (hobby, work) | ✘ all 4 positives are political | S001 (baking), S006 (nurse) |

Member A's set covers what ours lacks: **real** third-party targets (7 threads), real public-official backlash (4), real viral threads (6) and a brand complaint. v4 had 0 errors on all of them.

## 3. The policy question the held-out run makes concrete
v4 never labels a thread with fewer than 10 replies+quotes, or one with fewer than ~10 estimated attackers. Of our 21 synthetic positives, only 4 have ≥10 interactions, so **v4 cannot label ~17 of them by design**.

The team must decide whether a swarm of 3–9 accounts is a pile-on. (A2 definition: "multiple accounts". v4: "~5 attackers is an argument, not a swarm".)
- **If no:** state the ≥10 scope in the report, and re-label small synthetic swarms as out of scope **through human review, not to match predictions**.
- **If yes:** the precheck and `min_attackers_to_label` are a measured recall limitation (0/6 held-out), and lowering them needs a **new** held-out set to evaluate. The current one has now been used.

## 4. Integration status
- ✅ **Done:** `evaluation/run_member_a_v4.py` converts scenarios into v4's fixture format and runs the unmodified labeler in replay mode. It also writes a Member-A-format CSV, and Member A's own `test_policy_labeler.py` gives identical predictions on it. Fixture assumptions are listed in the script and in each output JSON.
- ⏳ **Still missing (real data):**
  - a **fresh real held-out set**: ≥10 conversations collected after 2026-11-27, including control-feed threads (`src/collect_data.py --control-feed`), annotated blind by two reviewers **before** v4 runs on them;
  - Member A's real-data `fixtures/` and `predictions.csv`, to reproduce the development-set numbers.

## 5. How to report both in the final report
- **Development set (real, n = 23 conversations, human-reviewed labels, in-sample):** v4 local NLI labels 3/5 pile-on posts and 8/17 attacking replies with 0 false positives. These rules and thresholds were tuned on the same data.
- **Independent held-out (synthetic, n = 15 scenarios, reviewed labels):** v4 labels 0/6 small pile-ons and 0/9 non-pile-ons. Every miss is the ≥10-interaction / ≥10-attacker scope, and stage 2 alone finds 20 of 43 directed attacks.
- **One linking sentence:** v4 is precise on large real swarms it was tuned on, but its scope excludes small swarms entirely, and it has not yet been tested on unseen large swarms.
