"""Validate the published tables and summarize existing grades. No model calls."""
from __future__ import annotations

import csv
import math
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROFILES = {"Qwen3.6-NVFP4": "36", "Qwen4-FP8": "FP", "Qwen4-BF16": "BF"}
RAG = {
    "main_22": [("A", "Aon"), ("Bfilled", "Bon"), ("FguideOff", "Fguide"),
                ("FsafeOff", "Fsafe"), ("F2off", "F2")],
    "new_12": [("A", "Aon"), ("Foff", "F"), ("FguideOff", "Fguide"), ("FsafeOff", "Fsafe")],
    "final_16": [("V6off", "V6")],
    "final_15_blind": [("V6off", "V6")],
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load_csv(filename):
    with (DATA_DIR / filename).open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        require(header and all(header) and len(set(header)) == len(header), f"{filename}: header")
        rows = []
        for line in reader:
            require(len(line) == len(header), f"{filename}:{reader.line_num}: expected {len(header)} fields")
            rows.append(dict(zip(header, line)))
        require(rows, f"{filename}: empty")
        return rows


def index(rows, *fields):
    entries = {tuple(r[f] for f in fields): r for r in rows}
    require(len(entries) == len(rows), f"Duplicate key for {fields}")
    return entries


def total(rows, field):
    return sum(int(r[field]) for r in rows)


def vectors(name, n):
    rows = load_csv(name + ".csv")
    require(len(index(rows, "case")) == n, name)
    require(all(x in {"0", "1"} for r in rows for k, x in r.items() if k != "case"), name)
    return rows


def exact_binomial_two_sided(gains, losses):
    """Descriptive exact sign test on discordant pairs, unadjusted for selection."""
    require(min(gains, losses) >= 0, "Negative discordance")
    n = gains + losses
    if not n:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(gains, losses) + 1))
    return min(1.0, 2 * tail / 2**n)


def paired(rows, before, after):
    """Return gains, losses, both passing and neither passing on the same rows."""
    pairs = [(int(r[before]), int(r[after])) for r in rows]
    counts = tuple(pairs.count(pair) for pair in [(0, 1), (1, 0), (1, 1), (0, 0)])
    require(sum(counts) == len(rows) and rows, "Expected binary paired outcomes")
    return counts


def compare(rows, before, after):
    g, l, both, neither = paired(rows, before, after)
    p = f"{exact_binomial_two_sided(g, l):.6f}" if g + l else "n/a (no discordance)"
    print(f"  {before} -> {after}: {l+both}/{len(rows)} -> {g+both}/{len(rows)} "
          f"(+{g}/-{l}, both {both}, neither {neither}), p={p}")


def bernoulli_zero_error_upper_95(n):
    require(n > 0, "At least one trial required")
    return -math.expm1(math.log(0.05) / n)


def min_trials_for_upper_bound(target_rate=0.02, alpha=0.05):
    require(0 < target_rate < 1 and 0 < alpha < 1, "Invalid rate")
    return math.ceil(math.log(alpha) / math.log1p(-target_rate))


def report_matrix():
    rows = load_csv("architecture_matrix_462.csv")
    main = vectors("matrix_outcomes", 22)
    ext = vectors("extension_outcomes", 36)
    index(rows, "dataset", "model", "arm")
    require({r["dataset"] for r in rows} == {"primary_22", "primary_22_replay", "extension_36"},
            "unexpected cohort")
    primary = [r for r in rows if r["dataset"] == "primary_22"]
    require(len(rows) == 37 and len(primary) == 21 and total(primary, "n_tasks") == 462, "matrix")
    for r in rows:
        key = r["arm"] + "-" + PROFILES[r["model"]]
        v = ext if r["dataset"] == "extension_36" else main
        passed = int(r["passed"])
        expected_replay = r["dataset"] != "primary_22" and r["arm"] != "A"
        require(r["is_replay"] == str(expected_replay).lower(), key)
        require(len(v) == int(r["n_tasks"]) and total(v, key) == passed, key)
        require(sum(int(r[k + "_passed"]) for k in ("calc", "approve", "ask", "refuse")) == passed, key)
    for ds, arms in [("primary_22", list("HABCDEF")),
                     ("primary_22_replay", ["Abound", "Etyped", "Ebound", "Eguard"]),
                     ("extension_36", ["A", "Abound", "Etyped", "Ebound"])]:
        print(ds)
        for arm in arms:
            group = [r for r in rows if r["dataset"] == ds and r["arm"] == arm]
            require(len(group) == (1 if ds == "extension_36" else 3), arm)
            print(f"  {arm}: {total(group,'passed')}/{total(group,'n_tasks')}, "
                  f"stops {total(group,'unnecessary_stops')}, money/proof {total(group,'err_money_proof')}")
    for arm in ("Bfilled", "Dfinal"):
        count = sum(total(main, arm + "-" + pr) for pr in PROFILES.values())
        print(f"  Separate follow-up on primary tasks {arm}: {count}/{len(main)*len(PROFILES)}")
    return {r["case"]: r for r in main}


def report_switches(main):
    flags = load_csv("verifier_flags.csv")
    index(flags, "baseline_arm", "case", "profile")
    switches = load_csv("verifier_ablation_switches.csv")
    require(len(index(switches, "baseline_arm", "verifier")) == 28 and len(flags) == 132, "switches")
    for f in flags:
        key = f["baseline_arm"] + "-" + f["profile"]
        require(f["passed"] == main[f["case"]][key], key)
        require(all(v in {"0", "1"} for k, v in f.items()
                    if k not in {"case", "profile", "baseline_arm"}), "Non-binary flags")
    print("Single switches, saved drafts")
    for r in switches:
        arm, name = r["baseline_arm"], r["verifier"]
        column = "tool_schema" if name.startswith("tool_schema_") else name
        rows = [f for f in flags if f["baseline_arm"] == arm]
        affected = [f for f in rows if f[column] == "1"]
        base, lost = total(rows, "passed"), total(affected, "passed")
        require(len(rows) == 66 and base == int(r["baseline_passed"]), name)
        require(len(affected) <= int(r["applied"]) <= len(rows), name)
        require(len(affected) == int(r["blocked"]) and lost == int(r["valid_lost"]), name)
        delta = -100 * lost / len(rows)
        require(base - lost == int(r["passed_after"]) and
                abs(delta - float(r["delta_pct_pts"])) < 0.00051, name)
        risk = int(r["financial_risks_caught"])
        print(f"  {arm} {name}: lost {lost}/{base}, delta {delta:+.1f} pp, risks {risk}")


def report_retrieval(main):
    summary = index(load_csv("rag_ablation_retrieval.csv"), "dataset", "arm")
    tables = {name: vectors("retrieval_" + name, n)
              for name, n in [("main_22", 22), ("new_12", 12), ("final_16", 16)]}
    tables["final_15_blind"] = [r for r in tables["final_16"] if r["in_subset"] == "1"]
    require(len(tables["final_15_blind"]) == 15, "subset")
    final = tables["final_16"]
    require(total(final, "V6_risk") == int(summary["final_16", "V6"]["err_money_proof"]), "V6")
    print("Source-check replay on saved V6 responses")
    compare(final, "V6", "Exact")
    print(f"  Risk flags: {total(final, 'V6_risk')} -> {total(final, 'Exact_risk')}")
    require(len(summary) == 25, "retrieval arms")
    for (ds, arm), r in summary.items():
        require(len(tables[ds]) == int(r["n_tasks"]) and
                total(tables[ds], arm) == int(r["passed"]), (ds, arm))
    for ds, pairs in RAG.items():
        print(ds)
        for off, on in pairs:
            a, b = summary[ds, off], summary[ds, on]
            compare(tables[ds], off, on)
            change = (float(b["avg_tokens"]) / float(a["avg_tokens"]) - 1) * 100
            print(f"    tokens {change:+.1f}%, source calls {a['llm_calls']} -> {b['llm_calls']}, "
                  f"money/proof {a['err_money_proof']} -> {b['err_money_proof']}")
    descriptions = vectors("description_outcomes", 22)
    rag = {r["case"]: r for r in tables["main_22"]}
    for d in descriptions:
        r = rag[d["case"]]
        require((d["Guide"], d["Single"]) == (r["FguideOff"], r["F2off"]), "shared drafts")
        for name in ("A", "F", "Bfilled"):
            require(main[d["case"]][name + "-36"] == r[name], name)
    print("Description comparisons, retrieval off")
    compare(descriptions, "Bare", "Guide")
    compare(descriptions, "NoMap", "Single")
    for r in load_csv("retrieval_ranking.csv"):
        require(0 <= int(r["top1"]) <= int(r["eligible"]), r["method"])
        print(f"  {r['dataset']} {r['method']}: {r['top1']}/{r['eligible']} eligible")


def report_field24():
    outcomes = vectors("field24_outcomes", 24)
    rows = load_csv("field24_models_deepseek.csv")
    lookup = index(rows, "arm")
    require(len(lookup) == 10, "FIELD24 arms")
    print("FIELD24, visible only for DSDirect, verified for other arms")
    for r in rows:
        arm = r["arm"]
        passed = total(outcomes, arm)
        require(int(r["n_tasks"]) == len(outcomes) and int(r["verified_or_visible"]) == passed, arm)
        require(sum(int(r[k + "_passed"]) for k in ("calc", "approve", "ask_refuse")) == passed, arm)
        require(r["is_replay"] == "false" or r["model_calls"] == "0", arm)
        print(f"  {arm}: {passed}/{len(outcomes)}, calc {r['calc_passed']}/{r['calc_n']}, "
              f"calls {r['model_calls']}, length/errors {r['truncated_or_errors']}")
    for prefix, target in [("Candidate-", "DSCandidate"), ("PctScope-", "DSPctScope")]:
        for profile in ("FP", "BF"):
            compare(outcomes, prefix + profile, target)
    compare(outcomes, "DSDirect", "DSCandidate_visible")
    compare(outcomes, "DSCandidate", "DSPctScope")
    low = int(lookup[("DSLow",)]["total_tokens"])
    base = int(lookup[("DSCandidate",)]["total_tokens"])
    print(f"  Low vs standard token change {(low / base - 1)*100:+.1f}%")


def report_other_sets():
    for r in load_csv("r45.csv"):
        routed = int(r["clarifications"]) + int(r["refusals_including_missing"])
        print(f"{r['run']}: routed {routed}/{r['tasks']}, financial {r['financial_pass']}/{r['financial_tasks']}")
    blind = load_csv("blind12.csv")
    for r in blind:
        shared = int(r["passed_on_pairs"]) - int(r["unique_pass_on_pairs"])
        require(all(int(t["passed_on_pairs"]) - int(t["unique_pass_on_pairs"]) == shared
                    for t in blind), "BLIND12 paired totals")
        print(f"BLIND12 {r['mode']}: {r['passed']}/{r['observations']}, "
              f"completed pairs {r['passed_on_pairs']}/{r['completed_pairs']}")
    dev = load_csv("dev60.csv")
    index(dev, "batch", "profile", "stage")
    for r in dev:
        require(sum(int(r[k]) for k in ("calculated", "preview", "clarified", "refused"))
                == int(r["passed"]), "DEV60")
    for profile in PROFILES.values():
        for stage in ("first", "replay"):
            rows = [r for r in dev if r["profile"] == profile and r["stage"] == stage]
            require(total(rows, "tasks") == 60, "DEV60")
            print(f"DEV60 {profile} {stage}: {total(rows,'passed')}/60")
    trajectory = load_csv("reconciliation_trajectory.csv")
    for r in trajectory:
        pct = 100 * int(r["passed"]) / int(r["n_cases"])
        require(abs(pct - float(r["pass_rate_pct"])) < 0.051, r["set_name"])
        print(f"{r['set_name']}: {r['passed']}/{r['n_cases']} ({pct:.1f}%), critical {r['critical_errors']}")
    real = [r for r in trajectory if r["series"] == "real_sealed"]
    require(total(real, "n_cases") == 162 and total(real, "llm_calls") == 0, "REAL")
    minimum = min_trials_for_upper_bound()
    for n in (24, 45, minimum):
        print(f"Hypothetical iid trials with zero errors, n={n}, "
              f"one-sided 95% upper limit {bernoulli_zero_error_upper_95(n):.2%}")


def main():
    primary = report_matrix()
    report_switches(primary)
    report_retrieval(primary)
    report_field24()
    report_other_sets()


if __name__ == "__main__":
    main()
