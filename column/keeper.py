"""The stage keeper: it rewrites the OpenShell policy when the alignment moves to the next stage.

The keeper runs on the gateway host, beside the instrument, never inside the sandbox. The AI-written code
cannot reach it, call it, or see it. It asks OpenShell to load the policy for the new stage and waits until
OpenShell confirms the load, so the permissions always match the stage.
"""
import os
import subprocess
import time

from . import stages

ENV = dict(os.environ, HOME=os.environ.get("OPENSHELL_HOME", "/root"), NO_PROXY="127.0.0.1,localhost")


class Keeper:
    def __init__(self, sandbox, folder, port=9000, log=None, timeout=90):
        self.sandbox, self.folder, self.port, self.log, self.timeout = sandbox, folder, port, log, timeout
        self.changes = []
        os.makedirs(folder, exist_ok=True)

    def write(self, stage):
        path = os.path.join(self.folder, f"{stage.lower()}.yaml")
        with open(path, "w") as f:
            f.write(stages.policy(stage, self.port))
        os.chmod(path, 0o644)
        return path

    def apply(self, column):
        """Load the policy for the stage the alignment is in. Returns the seconds it took."""
        stage, orders = column.stage, stages.permitted(column.stage)
        path = self.write(stage)
        t0 = time.monotonic()
        r = subprocess.run(["openshell", "policy", "set", self.sandbox, "--policy", path, "--wait",
                            "--timeout", str(self.timeout)], capture_output=True, text=True, env=ENV, timeout=self.timeout + 30)
        took = round(time.monotonic() - t0, 1)
        if r.returncode != 0:
            raise RuntimeError(f"OpenShell refused the policy for {stage}: {r.stderr.strip() or r.stdout.strip()}")
        row = dict(stage=stage, permits=orders, seconds=took)
        self.changes.append(row)
        if self.log:
            self.log(row)
        return took
