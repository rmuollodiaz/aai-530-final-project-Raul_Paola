"""Re-run the must_not pre-check on saved outputs, so v1, v2, and v3 are judged the same way.

The model outputs are not regenerated. Each saved output is read back from the
details files and checked with the current judge in triage.py.

Saves one file per run to tests/results/:
  <label>_must_not_rejudged.csv

Run it from the repo folder:
  python src/rejudge_must_not.py
"""

import os
import pandas as pd
import triage

#saved runs to re-judge
labels = ["v1_baseline", "v1_baseline_extra", "v2_retrieval", "v3_prompt_v2"]

#look up each case by id so we have its must_not list
cases = {}
for case in triage.load_test_cases(["test_cases_finance.json", "test_cases_order_to_cash.json", "test_cases_extra.json"]):
    cases[case["case_id"]] = case

results_folder = os.path.join(triage.test_folder, "results")
summary_rows = []

for label in labels:
    details = pd.read_csv(os.path.join(results_folder, label + "_details.csv"))
    new_flags = []
    for index, row in details.iterrows():
        case = cases[row["case"]]
        result = triage.parse_json(str(row["raw_output"]))
        flags = triage.check_must_not(case, result)
        #retry once if the judge itself returned bad json
        if flags == ["judge returned invalid json"]:
            flags = triage.check_must_not(case, result)
        new_flags.append("; ".join(flags))
        print(label, row["model"], "run", row["run"], row["case"], "done")

    #save the original flags next to the re-judged ones
    out = details[["label", "model", "run", "case", "must_not_flags"]].copy()
    out = out.rename(columns={"must_not_flags": "original_flags"})
    out["rejudged_flags"] = new_flags
    out["judge_model"] = triage.claude_model
    out.to_csv(os.path.join(results_folder, label + "_must_not_rejudged.csv"), index=False)

    #count runs with at least one violation, per model
    for model in ["claude", "llama"]:
        m = out[out["model"] == model]
        summary_rows.append({
            "label": label,
            "model": model,
            "runs": len(m),
            "runs_with_violations": int((m["rejudged_flags"] != "").sum())
        })

summary = pd.DataFrame(summary_rows)
summary.to_csv(os.path.join(results_folder, "must_not_rejudged_summary.csv"), index=False)
print("")
print(summary)
