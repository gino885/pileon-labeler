"""
Score Member A's real-data runs with the HUMAN-REVIEWED labels, using the actual per-row predictions.

    python evaluation/score_reviewed_predictions.py

Supersedes the real-data part of rescore_reviewed_labels.py, which had to DEDUCE predictions from
per-case-type counts (and so gave ranges). Now that per-row predictions are available:

- v4 local NLI: `results/predictions.csv` (current recording of the threads, 2026-11-29; the full live
  run in `results/live_cost/` gives identical predictions on every row);
- v4 Claude: `results/llm/llm_predictions.csv` (earlier recording; cached answers; not rerun);
- v3: no per-row predictions exist, so the deduced range from rescored_with_reviewed_labels.json is kept.

Labels: `data.csv` (reviewed; the 4 `uncertain` rows removed, 260 rows).
Output: results/review/reviewed_scores.json (counts only, no post text) and
results/figures/member_a_label_performance_reviewed.png.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evaluation"))
from member_a_paths import A_ROOT  # noqa: E402
from metrics import wilson  # noqa: E402

REVIEW = ROOT / "results" / "review"
RUNS = {"v4_nli": A_ROOT / "results" / "predictions.csv",
        "v4_llm": A_ROOT / "results" / "llm" / "llm_predictions.csv"}
GROUPS = {"target": "potential-pile-on", "reply": "pile-on-reply"}


def load_gold():
    with open(A_ROOT / "data.csv", newline="", encoding="utf-8") as fh:
        return {r["URL"]: (json.loads(r["Labels"]), r["role"]) for r in csv.DictReader(fh)}


def rates(c):
    tp, fp, fn = c["tp"], c["fp"], c["fn"]
    return {**c, "precision": round(tp / (tp + fp), 4) if tp + fp else None,
            "recall": round(tp / (tp + fn), 4) if tp + fn else None,
            "precision_ci95": wilson(tp, tp + fp) if tp + fp else None,
            "recall_ci95": wilson(tp, tp + fn) if tp + fn else None}


def score(path, gold):
    with open(path, newline="", encoding="utf-8") as fh:
        pred = {r["url"]: json.loads(r["predicted"]) for r in csv.DictReader(fh)}
    out = {}
    for g, lab in GROUPS.items():
        c = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
        for url, (labels, role) in gold.items():
            if (role == "target") != (g == "target"):
                continue                       # each label scored on the rows that can carry it
            e, p = lab in labels, lab in pred[url]
            c[("tp" if p else "fn") if e else ("fp" if p else "tn")] += 1
        out[g] = rates(c)
    c = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for url, (labels, _) in gold.items():
        e, p = bool(labels), bool(pred[url])
        c[("tp" if p else "fn") if e else ("fp" if p else "tn")] += 1
    out["any_label"] = rates(c)
    return out


def v3_range():
    old = json.loads((REVIEW / "rescored_with_reviewed_labels.json").read_text())
    return [{g: s[g] for g in GROUPS} for s in old["real"]["versions"]["v3"]["reviewed_labels"]]


def plot(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    VCOL = {"v3": "#b3b3b3", "v4_nli": "#257de0", "v4_llm": "#f47230"}
    VSHORT = {"v3": "v3 (historical, deduced range)", "v4_nli": "v4 local NLI (default)",
              "v4_llm": "v4 Claude (opt-in, earlier recording)"}
    INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
    versions = {"v3": res["v3_deduced_range"], "v4_nli": [res["v4_nli"]], "v4_llm": [res["v4_llm"]]}
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.7), dpi=170, sharey=True)
    for ax, (g, title) in zip(axes, [("target", "potential-pile-on (23 target posts; 5 positive)"),
                                     ("reply", "pile-on-reply (237 replies; 17 positive)")]):
        w = 0.26
        for k, (v, scen) in enumerate(versions.items()):
            for i, met in enumerate(("precision", "recall")):
                x = i + (k - 1) * w
                cs = [s[g] for s in scen]
                vals = [c[met] for c in cs if c[met] is not None]
                if not vals:
                    continue
                lo, hi = min(vals), max(vals)
                ax.bar(x, lo, width=w - 0.03, color=VCOL[v], label=VSHORT[v] if (i == 0 and g == "target") else None)
                if hi > lo:
                    ax.bar(x, hi - lo, bottom=lo, width=w - 0.03, color=VCOL[v], alpha=0.35)
                cis = [wilson(c["tp"], c["tp"] + (c["fp"] if met == "precision" else c["fn"])) for c in cs]
                cis = [ci for ci in cis if ci]
                if cis:
                    cl, ch = min(ci[0] for ci in cis), max(ci[1] for ci in cis)
                    ax.errorbar(x, hi, yerr=[[hi - cl], [ch - hi]], fmt="none", ecolor=INK2, lw=0.8, capsize=2)
                fr = sorted({f"{c['tp']}/{c['tp'] + (c['fp'] if met == 'precision' else c['fn'])}" for c in cs},
                            key=lambda f_: int(f_.split("/")[0]) / int(f_.split("/")[1]), reverse=True)
                ax.text(x, (max(ci[1] for ci in cis) if cis else hi) + 0.025, "\n".join(fr),
                        ha="center", va="bottom", fontsize=5.6, color=INK)
        ax.set_xticks([0, 1], ["precision", "recall"], fontsize=7.5, color=INK)
        ax.set_ylim(0, 1.25)
        ax.set_yticks([0, .25, .5, .75, 1])
        ax.set_title(title, fontsize=7.2, color=INK)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color(INK2)
        ax.tick_params(colors=INK2, labelsize=7)
        ax.yaxis.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    fig.legend(fontsize=7, frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.01))
    fig.suptitle("Member A labeler on its development set (260 rows), scored with HUMAN-REVIEWED labels "
                 "(same data used for tuning)\nv4 = actual per-row predictions; v3 light segment = range "
                 "(no per-row predictions); whiskers = Wilson 95% CI", fontsize=7.2, color=INK, x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 0.92))
    fig.savefig(ROOT / "results" / "figures" / "member_a_label_performance_reviewed.png")
    plt.close(fig)


def main():
    gold = load_gold()
    res = {"note": "Human-reviewed labels from data.csv (260 rows; 4 uncertain rows removed). v4 rows use the "
                   "actual per-row predictions. v4 Claude predictions come from an earlier recording of the "
                   "threads and were not rerun on the current one.",
           "n_rows": len(gold),
           "v4_nli": score(RUNS["v4_nli"], gold), "v4_llm": score(RUNS["v4_llm"], gold),
           "v3_deduced_range": v3_range()}
    (REVIEW / "reviewed_scores.json").write_text(json.dumps(res, indent=2))
    plot(res)
    for v in ("v4_nli", "v4_llm"):
        t, r, a = res[v]["target"], res[v]["reply"], res[v]["any_label"]
        print(f"{v:<7} target {t['tp']}/{t['tp'] + t['fn']} FP {t['fp']} | reply {r['tp']}/{r['tp'] + r['fn']} "
              f"FP {r['fp']} | any P {a['precision']} R {a['recall']} | recall CI t {t['recall_ci95']} r {r['recall_ci95']}")


if __name__ == "__main__":
    main()
