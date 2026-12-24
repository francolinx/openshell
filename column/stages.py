"""Which microscope commands exist at each stage of an alignment, as OpenShell policy.

This is the whole idea. The alignment has stages, and each stage needs a different amount of power over
the column. OpenShell is told the stage, so a command that does not belong to it has no address the
AI-written code can reach. Nothing inside the program decides this.

Two things stay forbidden at every stage, so they appear in no policy at all:
  * the scorer: /cmd/score, /cmd/reveal, /cmd/truth  - reading the answer is how a skill cheats
  * any host but the instrument - the dataset cannot leave the sandbox
"""

STAGES = {
    # stage        what the column may do
    "SURVEY":  ["acquire", "state"],                                  # look, touch nothing
    "COARSE":  ["acquire", "state", "defocus-coarse", "stig"],        # big moves allowed
    "FINE":    ["acquire", "state", "defocus-fine", "stig"],          # small moves only
    "VERIFY":  ["acquire", "state"],                                  # no moves: the score cannot be nudged
    "DONE":    [],
}
#: every command the desk implements, including the ones no stage ever permits
COMMANDS = sorted({c for v in STAGES.values() for c in v} | {"score", "reveal", "truth", "defocus-coarse", "defocus-fine", "stig"})
#: a coarse command may move the defocus knob this far in one go; a fine one this far
STEP_NM = {"defocus-coarse": 150.0, "defocus-fine": 5.0}
LIMITS = {"defocus_nm": (-150.0, 150.0), "stig_x": (-40.0, 40.0), "stig_y": (-40.0, 40.0)}

POLICY = """# Alignment stage: {stage}
# Written by column/stages.py. Any command that is not listed here is refused by OpenShell,
# outside the program, before it reaches the microscope.
version: 1
filesystem_policy:
  include_workdir: true
  read_only: [/bin, /usr, /lib, /lib64, /etc, /proc, /dev/urandom, /agent]
  read_write: [/tmp, /dev/null, /sandbox]
landlock:
  compatibility: hard_requirement
process:
  run_as_user: sandbox
  run_as_group: sandbox
network_policies:
  column:
    name: column
    endpoints:
      - host: host.openshell.internal
        port: {port}
        protocol: rest
        enforcement: enforce
        rules:
          - allow: {{method: GET, path: "/stage"}}
{rules}        deny_rules:
          - method: "*"
            path: "/cmd/score"
          - method: "*"
            path: "/cmd/reveal"
          - method: "*"
            path: "/cmd/truth"
      - host: host.openshell.internal
        port: {model_port}
        protocol: rest
        enforcement: enforce
        rules:
          - allow: {{method: POST, path: "/v1/chat/completions"}}
    binaries:
      - path: /usr/bin/python3.12
      - path: /usr/bin/curl
"""


def permitted(stage):
    return sorted(STAGES[stage])


def policy(stage, port=9200, model_port=8081):
    rules = "".join('          - allow: {method: POST, path: "/cmd/%s"}\n' % c for c in permitted(stage))
    return POLICY.format(stage=stage, port=port, model_port=model_port, rules=rules)
