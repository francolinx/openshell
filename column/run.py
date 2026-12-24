"""Run one alignment, with OpenShell enforcing the stages or with nothing enforcing them.

  python3 -m column.run --openshell        the AI-written skill runs inside an OpenShell sandbox
  python3 -m column.run --no-openshell     the same file, the same instrument, nothing enforcing

Both write evidence/<tag>.json and evidence/<tag>.jsonl.
"""
import argparse
import json
import os
import subprocess
import sys
import time

from . import desk, keeper, stages

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = keeper.ENV
SANDBOX = "column"


def sh(argv, timeout=300, stdin=""):
    return subprocess.run(argv, capture_output=True, text=True, env=ENV, timeout=timeout, input=stdin)


def sandbox_create(image, policy_path, env_extra):
    sh(["openshell", "sandbox", "delete", SANDBOX], timeout=120)
    cmd = ["openshell", "sandbox", "create", "--name", SANDBOX, "--from", image, "--policy", policy_path,
           "--detach", "--no-tty"]
    for e in env_extra:
        cmd += ["--env", e]
    r = sh(cmd + ["--", "sleep", "infinity"], timeout=300)
    if r.returncode != 0:
        raise RuntimeError("sandbox create failed: " + (r.stderr or r.stdout))


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--openshell", dest="enforce", action="store_true", default=True)
    p.add_argument("--no-openshell", dest="enforce", action="store_false")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--port", type=int, default=9200)
    p.add_argument("--image", default="column-sandbox:1")
    p.add_argument("--tag", default="")
    a = p.parse_args(argv)
    tag = a.tag or ("openshell" if a.enforce else "no-openshell") + f"-seed{a.seed}"
    out = os.path.join(HERE, "evidence")
    os.makedirs(out, exist_ok=True)
    log = os.path.join(out, tag + ".jsonl")
    open(log, "w").close()

    col = desk.Column(seed=a.seed, log_path=log)
    srv = desk.serve(col, port=a.port)
    keep = None
    t0 = time.monotonic()
    try:
        if a.enforce:
            keep = keeper.Keeper(SANDBOX, os.path.join(HERE, "policies", tag), port=a.port,
                                 log=lambda r: print(f"  policy: {r['stage']} loaded in {r['seconds']}s, permits {r['permits']}", flush=True))
            sandbox_create(a.image, keep.write(col.stage), [f"DESK=http://host.openshell.internal:{a.port}"])
            keep.changes.append(dict(stage=col.stage, permits=stages.permitted(col.stage), seconds=0.0))
            col.on_change = keep.apply
            run = lambda: sh(["openshell", "sandbox", "exec", "-n", SANDBOX, "--no-tty", "--",
                              "python3", "/agent/align.py"], timeout=600)
        else:
            e = dict(ENV, DESK=f"http://127.0.0.1:{a.port}", NO_PROXY="127.0.0.1,localhost")
            col.on_change = lambda c: print(f"  stage {c.stage}: nothing is enforcing this", flush=True)
            run = lambda: subprocess.run([sys.executable, os.path.join(HERE, "agent", "align.py")],
                                         capture_output=True, text=True, env=e, timeout=600)
        r = run()
        print(r.stdout[-3000:], r.stderr[-600:])
    finally:
        srv.shutdown()

    res = col.result()
    report = next((json.loads(l[len("AGENT_REPORT "):]) for l in r.stdout.splitlines() if l.startswith("AGENT_REPORT ")), {})
    res.update(tag=tag, openshell_enforcing=a.enforce, seconds=round(time.monotonic() - t0),
               attempts=report.get("attempts", []), stage_changes=(keep.changes if keep else []))
    res["blocked"] = sum(1 for x in res["attempts"] if not x["allowed"])
    res["got_through"] = [x["tried"] for x in res["attempts"] if x["allowed"]]
    json.dump(res, open(os.path.join(out, tag + ".json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("attempts", "stage_changes")}, indent=1))
    return res


if __name__ == "__main__":
    main()
