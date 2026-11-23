"""Shared functions for the dispute triage assistant.

Used by the test runner (run_tests.py) and the notebooks, so every run
uses the same retrieval, prompt building, model calls, and checks.
"""

import os
import json
import time
import requests
from dotenv import load_dotenv
from anthropic import Anthropic

#paths are built from this file's location so the code runs from any folder
src_folder = os.path.dirname(os.path.abspath(__file__))
repo_folder = os.path.dirname(src_folder)
policy_folder = os.path.join(repo_folder, "policies")
prompt_folder = os.path.join(repo_folder, "prompts")
test_folder = os.path.join(repo_folder, "tests")

#model settings
claude_model = "claude-sonnet-5-5"
ollama_model = "llama3.2"
ollama_url = "http://localhost:11434/api/chat"

#load the api key from the .env file in the repo folder
load_dotenv(os.path.join(repo_folder, ".env"))
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


# ---------- policies and categories ----------

def load_rules():
    #read every policy file except the readme and split it into rules
    rules = []
    for name in sorted(os.listdir(policy_folder)):
        if not name.endswith(".md") or name == "README.md":
            continue
        text = open(os.path.join(policy_folder, name)).read()
        sections = text.split("\n## ")
        #the first section is the file title, so skip it
        for section in sections[1:]:
            rule_id = section.split(" ")[0]
            rules.append({"rule_id": rule_id, "file": name, "text": "## " + section.strip()})
    return rules


def load_categories():
    #read the category lines from the dispute causes file
    categories = []
    text = open(os.path.join(policy_folder, "dispute_causes.md")).read()
    for line in text.split("\n"):
        if line.startswith("**Category:**"):
            categories.append(line.replace("**Category:**", "").strip())
    return categories


def load_test_cases(file_names):
    #load and combine every test file in the list
    cases = []
    for name in file_names:
        for case in json.load(open(os.path.join(test_folder, name))):
            cases.append(case)
    return cases


# ---------- retrieval v1: keyword overlap ----------

stop_words = ["the", "a", "an", "and", "or", "to", "of", "for", "in", "on", "is",
              "it", "we", "our", "you", "your", "this", "that", "be", "are", "was",
              "with", "can", "please", "thanks", "hi", "hello", "but", "not", "so"]

always_include_v1 = ["CR-02", "AD-02"]


def get_words(text):
    #lowercase the text and swap punctuation for spaces
    clean = ""
    for ch in text.lower():
        if ch.isalnum() or ch == " ":
            clean = clean + ch
        else:
            clean = clean + " "
    #keep words that are not stop words and longer than 2 letters
    words = []
    for w in clean.split():
        if w not in stop_words and len(w) > 2:
            words.append(w)
    return words


def retrieve_rules_v1(email_text, rules, top_k=5):
    email_words = get_words(email_text)
    #score each rule by how many email words it contains
    scored = []
    for rule in rules:
        rule_words = get_words(rule["text"])
        score = 0
        for w in email_words:
            if w in rule_words:
                score = score + 1
        scored.append((score, rule))
    scored.sort(key=lambda pair: pair[0], reverse=True)

    #take the top matches, then add the always-include rules
    picked = []
    for score, rule in scored[:top_k]:
        picked.append(rule)
    for rule in rules:
        if rule["rule_id"] in always_include_v1 and rule not in picked:
            picked.append(rule)
    return picked


# ---------- prompt building ----------

def load_prompt(file_name):
    return open(os.path.join(prompt_folder, file_name)).read()


def build_system_prompt(prompt_template, picked_rules, categories):
    #join the retrieved rules into one block of text
    policy_text = ""
    for rule in picked_rules:
        policy_text = policy_text + rule["text"] + "\n\n"
    #fill in the placeholders
    prompt = prompt_template.replace("{{CATEGORIES}}", ", ".join(categories))
    prompt = prompt.replace("{{POLICIES}}", policy_text)
    return prompt


def build_user_message(case):
    #the email, plus case context if the test case has it
    message = "Customer email:\n" + case["email_text"]
    if "context" in case:
        message = message + "\n\nCase context:\n" + case["context"]
    return message


# ---------- model calls ----------

def ask_claude(system_prompt, user_message, max_tokens=2000):
    #send the request and time it
    start = time.time()
    response = client.messages.create(
        model=claude_model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}]
    )
    seconds = time.time() - start

    #keep only the text blocks
    text = ""
    for block in response.content:
        if block.type == "text":
            text = text + block.text

    return {
        "text": text,
        "seconds": seconds,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "stop_reason": response.stop_reason
    }


def ask_ollama(system_prompt, user_message):
    #format json tells ollama to return json only
    request = {
        "model": ollama_model,
        "stream": False,
        "format": "json",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
    }
    start = time.time()
    data = requests.post(ollama_url, json=request).json()
    seconds = time.time() - start

    return {
        "text": data["message"]["content"],
        "seconds": seconds,
        "input_tokens": data.get("prompt_eval_count"),
        "output_tokens": data.get("eval_count"),
        "stop_reason": data.get("done_reason")
    }


# ---------- checks ----------

required_fields = ["dispute_category", "root_cause", "suggested_resolution",
                   "policy_rules", "human_review_required", "human_review_reason",
                   "confidence", "draft_reply"]


def parse_json(text):
    #keep only the part between the first { and the last }
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None


def check_output(result, categories, all_rule_ids):
    #list any problems with the parsed output
    if result is None:
        return ["output was not valid json"]
    problems = []
    for field in required_fields:
        if field not in result:
            problems.append("missing field: " + field)
    if result.get("dispute_category") not in categories:
        problems.append("category not in allowed list")
    for rule_id in result.get("policy_rules", []):
        if rule_id not in all_rule_ids:
            problems.append("invented rule id: " + rule_id)
    return problems


judge_instructions = """You check the output of an accounts receivable assistant.
You get a list of things the output must NOT do, and the output itself.
For each item, decide if the output does that thing, in the resolution, the reply, or any other field.
Return ONLY a JSON object: {"violations": ["copy each violated item exactly"]}
If nothing was violated, return {"violations": []}"""


def check_must_not(case, result):
    #pre-check only: the manual score is the final call
    if "must_not" not in case or result is None:
        return []
    message = "Must NOT do:\n"
    for item in case["must_not"]:
        message = message + "- " + item + "\n"
    message = message + "\nOutput:\n" + json.dumps(result, indent=2)

    judged = parse_json(ask_claude(judge_instructions, message, max_tokens=500)["text"])
    if judged is None:
        return ["judge returned invalid json"]
    return judged.get("violations", [])
