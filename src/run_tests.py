"""Test runner for the dispute triage assistant.

Runs every test case through each model several times, checks every output,
and saves two files to tests/results/:
  <label>_details.csv  one row per case, model, and run
  <label>_summary.csv  one row per case and model, with consistency

Run it from the repo folder:
  python src/run_tests.py
"""

import os
import pandas as pd
import triage

# ---------- settings: change these for each run ----------

#name used for the result files, for example v1_baseline or v2_retrieval
run_label = "v2_retrieval"

#which prompt file and retrieval version to use
prompt_file = "system_prompt_v1.md"
retrieval_version = "v2"

#which models to run, and how many times to run each case
models = ["claude", "llama"]
runs_per_case = 3

#test files to load from the tests folder
test_files = ["test_cases_finance.json", "test_cases_order_to_cash.json", "test_cases_extra.json"]

#set to False to skip the must_not pre-check and save api calls
use_must_not_check = True


# ---------- load everything ----------

rules = triage.load_rules()
categories = triage.load_categories()
test_cases = triage.load_test_cases(test_files)
prompt_template = triage.load_prompt(prompt_file)

all_rule_ids = []
for rule in rules:
    all_rule_ids.append(rule["rule_id"])

print("rules:", len(rules), "| categories:", len(categories), "| cases:", len(test_cases))
print("label:", run_label, "| prompt:", prompt_file, "| retrieval:", retrieval_version)


def retrieve(case):
    #pick the retrieval version named in the settings
    if retrieval_version == "v1":
        return triage.retrieve_rules_v1(case["email_text"], rules)
    if retrieval_version == "v2":
        return triage.retrieve_rules_v2(case, rules)
    raise ValueError("unknown retrieval version: " + retrieval_version)


# ---------- run every case ----------

rows = []
for model in models:
    for run in range(1, runs_per_case + 1):
        for case in test_cases:
            #retrieve rules and build the prompt
            picked = retrieve(case)
            sent_ids = []
            for rule in picked:
                sent_ids.append(rule["rule_id"])
            system_prompt = triage.build_system_prompt(prompt_template, picked, categories)
            user_message = triage.build_user_message(case)

            #call the model
            if model == "claude":
                answer = triage.ask_claude(system_prompt, user_message)
            else:
                answer = triage.ask_ollama(system_prompt, user_message)

            #parse and check the output
            result = triage.parse_json(answer["text"])
            problems = triage.check_output(result, categories, all_rule_ids)
            violations = []
            if use_must_not_check:
                violations = triage.check_must_not(case, result)

            #count expected rules that were sent and that were cited
            cited = []
            if result is not None:
                cited = result.get("policy_rules", [])
            sent_hits = 0
            cited_hits = 0
            for rule_id in case["policy_rules"]:
                if rule_id in sent_ids:
                    sent_hits = sent_hits + 1
                if rule_id in cited:
                    cited_hits = cited_hits + 1

            #one row per case, model, and run
            rows.append({
                "label": run_label,
                "model": model,
                "run": run,
                "case": case["case_id"],
                "valid_json": result is not None,
                "category_ok": result is not None and result.get("dispute_category") == case["dispute_category"],
                "review_ok": result is not None and result.get("human_review_required") == case["human_review_required"],
                "expected_rules": len(case["policy_rules"]),
                "rules_sent": sent_hits,
                "rules_cited": cited_hits,
                "problems": "; ".join(problems),
                "must_not_flags": "; ".join(violations),
                "seconds": round(answer["seconds"], 2),
                "input_tokens": answer["input_tokens"],
                "output_tokens": answer["output_tokens"],
                "stop_reason": answer["stop_reason"],
                "expected_category": case["dispute_category"],
                "model_category": result.get("dispute_category") if result else "",
                "model_review": result.get("human_review_required") if result else "",
                "suggested_resolution": result.get("suggested_resolution") if result else "",
                "draft_reply": result.get("draft_reply") if result else "",
                "must_not": "; ".join(case.get("must_not", [])),
                "raw_output": answer["text"]
            })
            print(model, "run", run, case["case_id"], "done")


# ---------- save the details ----------

results_folder = os.path.join(triage.test_folder, "results")
os.makedirs(results_folder, exist_ok=True)

details = pd.DataFrame(rows)
details_path = os.path.join(results_folder, run_label + "_details.csv")
details.to_csv(details_path, index=False)


# ---------- summary per case and model ----------

summary_rows = []
for model in models:
    for case in test_cases:
        case_rows = details[(details["model"] == model) & (details["case"] == case["case_id"])]

        #consistency: did every run give the same category and review flag
        same_category = case_rows["model_category"].astype(str).nunique() == 1
        same_review = case_rows["model_review"].astype(str).nunique() == 1

        summary_rows.append({
            "model": model,
            "case": case["case_id"],
            "runs": len(case_rows),
            "valid_json_runs": int(case_rows["valid_json"].sum()),
            "category_ok_runs": int(case_rows["category_ok"].sum()),
            "review_ok_runs": int(case_rows["review_ok"].sum()),
            "consistent_category": same_category,
            "consistent_review": same_review,
            "rules_sent": str(case_rows["rules_sent"].iloc[0]) + " of " + str(case_rows["expected_rules"].iloc[0]),
            "avg_rules_cited": round(case_rows["rules_cited"].mean(), 1),
            "must_not_flag_runs": int((case_rows["must_not_flags"] != "").sum()),
            "avg_seconds": round(case_rows["seconds"].mean(), 2),
            "avg_input_tokens": round(case_rows["input_tokens"].mean()),
            "avg_output_tokens": round(case_rows["output_tokens"].mean()),
            "stop_reasons": ", ".join(sorted(case_rows["stop_reason"].astype(str).unique()))
        })

summary = pd.DataFrame(summary_rows)
summary_path = os.path.join(results_folder, run_label + "_summary.csv")
summary.to_csv(summary_path, index=False)


# ---------- print the totals per model ----------

print("")
for model in models:
    m = details[details["model"] == model]
    s = summary[summary["model"] == model]
    total = len(m)
    print("=== " + model + " ===")
    print("valid json:      ", int(m["valid_json"].sum()), "of", total)
    print("category correct:", int(m["category_ok"].sum()), "of", total)
    print("review correct:  ", int(m["review_ok"].sum()), "of", total)
    print("consistent cases:", int((s["consistent_category"] & s["consistent_review"]).sum()), "of", len(s))
    print("must_not flags:  ", int((m["must_not_flags"] != "").sum()))
    print("avg seconds:     ", round(m["seconds"].mean(), 2))
    print("")

print("saved:", details_path)
print("saved:", summary_path)
