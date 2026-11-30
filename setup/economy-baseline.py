# Research-only comparator for the research-economy figure (our comparator, not the organisers' benchmark).
#
#   python3 setup/economy-baseline.py <kickoff>/challenges/dossier/web/corpus/sample [stage]
#
# Strategy: spend one Nimble research run per company (25 units on the sample mock, the same
# price economy-check.sh measures from the mock's call log) and keep the research run's own
# claims as the answer. It scores the companies economy_score.py scores (those with an answer
# key for the stage, epoch 0) with the same comparison rule, copied from setup/economy_score.py.
# It does not call the service or the mock: it reads the mock's canned research answers from the
# corpus files, so it is generous to the comparator (no excerpt check, no failed runs).
import json, os, sys

CORPUS, STAGE = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "4")
RESEARCH_UNITS = 25

norm = lambda v: str(v).strip().lower()
def same(field, got, exp):  # verbatim from setup/economy_score.py
    if isinstance(exp, dict) and "list" in exp:
        exp = exp["list"]
        if got is None: return exp == []
        if field == "executives":
            return {(norm(x["title"]), norm(x["name"])) for x in exp} == {(norm(x.get("title")), norm(x.get("name"))) for x in got}
        return {norm(x) for x in exp} == {norm(x) for x in got}
    if isinstance(exp, list): return any(same(field, got, e) for e in exp)
    if exp is None: return got is None
    return got is not None and norm(got) == norm(exp)

key = json.load(open(os.path.join(CORPUS, "key.json")))
units = ok = fields = 0
for dom, k in key.items():
    exp = ((k.get("expected") or {}).get(STAGE) or {}).get("0")
    if not exp:
        continue
    page = json.load(open(os.path.join(CORPUS, f"{dom}.json")))
    claims = ((page.get("research") or {}).get("nimble") or {}).get("0") or []
    got = {}
    for c in claims:  # first claim per field, as a research-first service would take it
        got.setdefault(c.get("field"), c.get("value"))
    right = [f for f, e in exp.items() if f in got and same(f, got[f], e)]
    units += RESEARCH_UNITS; ok += len(right); fields += len(exp)
    print(f"{dom:26} research claims {len(claims)}  correct {len(right)}/{len(exp)}  {', '.join(right) or '-'}")
print(f"\nresearch only: {units} units for {ok} correct of {fields} fields -> "
      f"{units / ok if ok else float('inf'):.2f} units per correct field")
