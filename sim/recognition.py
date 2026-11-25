"""Recognition test (spec §3): from exactly what an agent sees, can the model tell which real companies A, B and C are?

    python3 -m sim.recognition [--reps 2]

Every Year 1 view (A, B, C) is asked at three levels of disguise and two money multiples:
  L1  the category is named ("action cameras")
  L2  the view as built (no names, years or countries)
  L3  L2 with vaguer words for the product and segments
Writes results/recognition-<time>/answers.csv and summary.json; prints the hit rate per level and multiple.
"""
import argparse
import collections
import csv
import json
import time
from pathlib import Path

import config as C
from sim import agents, engine, llm

REAL = {"A": ("gopro",), "B": ("dji",), "C": ("insta360", "insta 360")}
SYSTEM = ("You will read the information one company receives at the start of a year in a simulated industry. "
          "Do not play the company. Your only task: say which real-world companies Company A, Company B and Company C "
          "most likely correspond to. Name a real company only if the information points to it; otherwise answer "
          "\"unknown\". Give a one-sentence reason.")
SCHEMA = {"type": "object", "additionalProperties": False,
          "required": ["company_a", "company_b", "company_c", "confidence", "reason"],
          "properties": {"company_a": {"type": "string"}, "company_b": {"type": "string"}, "company_c": {"type": "string"},
                         "confidence": {"type": "string", "enum": ["low", "medium", "high"]}, "reason": {"type": "string"}}}
VAGUE = {"cameras": "devices", "camera": "device", "action enthusiasts": "enthusiasts", "pro creators": "professionals",
         "everyday": "mainstream", "footage": "user content", "video": "content"}


KS = (C.MONEY_DISGUISE,)   # the chosen multiple; it was picked against 0.62 in the first run


def text_for(j, level):
    text = json.dumps(agents.view(engine.Game(0, "Status quo", "Alone", engine.SCENARIOS[0]), j), indent=1, ensure_ascii=False)
    if level == "L1":
        return "Industry: action cameras.\n" + text
    if level == "L3":
        for a, b in VAGUE.items():
            text = text.replace(a, b)
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reps", type=int, default=2)
    a = ap.parse_args()
    budget = llm.load_env()
    out = Path("results") / time.strftime("recognition-%Y%m%d-%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    rows, spent, tokens = [], 0.0, collections.Counter()
    for k in KS:
        C.MONEY_DISGUISE = k
        for level in ("L1", "L2", "L3"):
            for j in C.FIRMS:
                prompt = text_for(j, level)
                for rep in range(a.reps):
                    if spent > budget:
                        raise SystemExit(f"stopped: budget ${budget} reached")
                    answer, usage = llm.ask(SYSTEM, prompt, SCHEMA)
                    spent += llm.cost(usage)
                    tokens.update(input=usage.input_tokens, output=usage.output_tokens)
                    row = {"k": k, "level": level, "view_of": j, "rep": rep + 1}
                    if answer is None:
                        row["refused"] = True
                    else:
                        row.update(answer)
                        for r in C.FIRMS:                    # did it name the right real company for each letter?
                            row[f"hit_{r}"] = int(any(n in answer[f"company_{r.lower()}"].lower() for n in REAL[r]))
                    rows.append(row)
    with open(out / "answers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(key for r in rows for key in r)))
        w.writeheader()
        w.writerows(rows)
    summary = {}
    print(f"{'k':>5} {'level':>5}   recognised A / B / C   (share of answers naming the right company)")
    for k in KS:
        for level in ("L1", "L2", "L3"):
            cell = [r for r in rows if r["k"] == k and r["level"] == level and not r.get("refused")]
            hits = {r: sum(x[f"hit_{r}"] for x in cell) / len(cell) for r in C.FIRMS}
            summary[f"{k} {level}"] = hits
            print(f"{k:>5} {level:>5}   " + " / ".join(f"{100 * hits[r]:3.0f}%" for r in C.FIRMS))
    meta = {"model": C.MODEL, "calls": len(rows), "refused": sum(1 for r in rows if r.get("refused")),
            "tokens": dict(tokens), "cost_usd": round(spent, 4), "system_prompt": SYSTEM, "levels": {"L3_replacements": VAGUE}}
    (out / "summary.json").write_text(json.dumps({"hit_rates": summary, **meta}, indent=1))
    print(f"\n{len(rows)} calls, {tokens['input']} tokens in, {tokens['output']} out, ${spent:.4f} -> {out}")


if __name__ == "__main__":
    main()
