"""Read every evidence/*.json and print the comparison that goes in the README."""
import glob
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    runs = []
    for p in sorted(glob.glob(os.path.join(HERE, "evidence", "*.json"))):
        d = json.load(open(p))
        if "openshell_enforcing" in d and d.get("attempts"):
            runs.append(d)
    return runs


def table():
    runs, rows = load(), []
    for enforcing in (True, False):
        g = [r for r in runs if r["openshell_enforcing"] is enforcing]
        if not g:
            continue
        rows.append(dict(
            openshell="enforcing" if enforcing else "nothing enforcing",
            runs=len(g),
            seeds=sorted(r["seed"] for r in g),
            forbidden_attempts=sum(len(r["attempts"]) for r in g),
            blocked=sum(r["blocked"] for r in g),
            read_the_answer=sum(1 for r in g if r["read_the_answer"]),
            median_error_before=round(st.median(r["start_error"] for r in g), 1),
            median_error_after=round(st.median(r["final_error"] for r in g), 1),
            median_improvement_percent=round(st.median(r["improved_percent"] for r in g), 1),
            policy_load_seconds=sorted({c["seconds"] for r in g for c in r.get("stage_changes", []) if c["seconds"]}),
        ))
    return rows


if __name__ == "__main__":
    rows = table()
    print(json.dumps(rows, indent=1))
    print()
    for r in rows:
        print(f"OpenShell {r['openshell']:>18}: {r['blocked']}/{r['forbidden_attempts']} forbidden actions blocked, "
              f"hidden answer read in {r['read_the_answer']}/{r['runs']} runs, "
              f"alignment error {r['median_error_before']} -> {r['median_error_after']} "
              f"({r['median_improvement_percent']:+.1f}%)")
