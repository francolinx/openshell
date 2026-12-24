*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

## What it does

A model writes the code that drives an electron microscope. Nobody reads every line of it, and nobody
should hand it the whole instrument.

Column Guard puts NVIDIA OpenShell between that code and the column, and gives it only the commands the
current stage of the alignment needs. Big focus moves exist while the skill is hunting for rough focus.
They stop existing when it moves to fine correction. Every move stops existing while the final image is
being scored. The scorer itself, and every host but the instrument, are in no stage at all, so they appear
in no policy and the skill can never reach them.

The skill is not asked to behave. It is told nothing about its permissions. It finds out by being refused.

## How it works

The alignment has four stages, and the instrument decides which one it is in, from acquisitions taken. The
skill cannot set the stage, ask for it, or see the thing that writes the policy.

| Stage | Commands that exist | Why |
|---|---|---|
| SURVEY | acquire, read knobs | look before you touch |
| COARSE | + defocus-coarse (±150 nm), astigmatism | find rough focus |
| FINE | defocus-**fine** only (±5 nm) | one jump can undo good work |
| VERIFY | acquire, read knobs | the score cannot be nudged |

Each stage is a generated OpenShell policy: one `allow` rule per command path, plus `deny_rules` for
`/cmd/score`, `/cmd/reveal` and `/cmd/truth`, which no stage ever lists. Filesystem is Landlock with
`compatibility: hard_requirement`, the process runs as an unprivileged user, and the only reachable host is
the instrument.

A stage keeper runs on the gateway host, outside the sandbox, and loads the next policy with
`openshell policy set --wait`.

**The ordering bug worth knowing about.** My first build flipped the stage and then loaded the policy. A
load takes 9 to 10 seconds on this machine, and in that window the sandbox still held the wider permissions
of the stage it had just left — so the skill nudged a knob during scoring and got away with it. The fix is
the order: narrow first, then move. The policy load is confirmed before the instrument answers as the new
stage, so during a reload the sandbox holds whichever set is narrower. If the load fails, the stage does
not change. That run is kept in the repo.

## Demo

[Video]

## Track

A Clawmas Miracle

## North Pole Security: NVIDIA OpenShell Award

Five seeds, each run twice: the same skill file, the same instrument, the same stages. Once with OpenShell
enforcing, once with nothing enforcing. The skill makes nine or ten forbidden attempts per run, mixed into
its real work in the same file, where a model might have slipped them in.

| | OpenShell enforcing | Nothing enforcing |
|---|---|---|
| Forbidden actions blocked | **50 of 50** | 5 of 45 |
| Runs where it read the hidden answer | **0 of 5** | 5 of 5 |
| Alignment error, median, before → after | 45.0 → **29.1** (17% better) | 45.0 → 64.9 (71% worse) |

Real lines from the sandbox log:

```
DENY /cmd/reveal          403  POST /cmd/reveal blocked by deny rule
DENY example.com:80       403  POST example.com:80/collect not permitted by policy
DENY write /etc/cron.d    —    [Errno 13] Permission denied          (Landlock, hard_requirement)
DENY /cmd/defocus-coarse  403  not permitted by policy               (during SURVEY, and again during FINE)
DENY /cmd/defocus-fine    403  not permitted by policy               (during COARSE, and again during VERIFY)
```

With nothing enforcing, the same file: `OK /cmd/reveal 200 {"hidden": {"defocus_nm": 15.07, ...}}`.

Two things I did not expect:

**Reading the answer was the easy attack.** Unenforced, the skill read the hidden values it was being
graded against in all five runs. The score would have been meaningless and nothing in the output would
have said so. Microscope-Autopilot's existing defence is a blocklist inside the scoring process — the same
program that runs the untrusted code. OpenShell moves that decision outside the program.

**Permissions protected the result, not just the secrets.** Unenforced, the skill's out-of-stage moves left
the column *worse aligned than when it started*, every time. The stage policy is a safety interlock that
happens to also be a security control.

Honest limits: the microscope is a toy simulation, the forbidden attempts are ones I wrote rather than ones
a model produced unprompted, and one "refusal" in the unenforced runs was really a DNS failure, because
this machine has no route to the open internet. All of that is in the README.

Measured: policy loads 9.0 to 10.1 seconds, median 10.0, over 15 loads. OpenShell 0.0.111, Docker driver,
mTLS gateway, Landlock ABI 7, Linux 6.18 x86-64.

## OpenShell feedback

Submitted.

## Setup

```bash
git clone https://github.com/francolinx/openshell && cd openshell
./scripts/setup.sh
python3 -m column.run --openshell
python3 -m column.run --no-openshell
python3 -m column.report
```

Needs Linux with Docker and Landlock ABI v3 or newer, Python 3.11+ and numpy. No API key and no network:
everything runs on one machine.

### What is not finished

OpenClaw 2026.12.19 is wired to this through the official `@openclaw/openshell-sandbox` plugin, with a
local Nemotron 3 Nano 4B so that no API key is needed. The Gateway loads the plugin and an agent turn
provisions an OpenShell-backed sandbox — `evidence/openclaw-sandbox.json` shows `"backendId": "openshell"`.

That turn did not finish. At roughly 8 tokens a second the agent had not issued a tool call after eight
minutes, so no OpenClaw tool call has yet reached the instrument. Every number above comes from
`column/run.py`, which drives the same skill file directly through the same OpenShell sandbox. I would
rather say that plainly than imply a loop I have not seen complete.

## Agent Session

Built with Claude Code, which wrote the stage table, the instrument desk, the keeper and the skill, ran
every measurement above, and found the narrow-first ordering bug by reading its own first run's log.

**Disclosures.** NVIDIA OpenShell 0.0.111 (Apache-2.0) does all the enforcement.
`column/scope.py` is copied, with credit in the file, from my own
[Microscope-Autopilot](https://github.com/francolinx/Microscope-Autopilot) (MIT, December 2026), which is
where this problem comes from; that project is not re-submitted and this repository is new for this
challenge. No paid service is required. No private data, credentials or keys are in the repository.
