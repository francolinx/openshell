# The demo video

## What is in this folder

`video/openshell-evidence.mp4` — 28 seconds, 1280×720, no audio. A side-by-side replay of a real run:
the same skill file with OpenShell enforcing and with nothing enforcing, the stage chips narrowing as the
alignment moves on, the running block count, and the five-seed table at the end. Every line in it comes
from `evidence/openshell-seed1.jsonl` and `evidence/no-openshell-seed1.jsonl`; nothing is re-enacted.

Rebuild it with `node video/rec.js && ffmpeg -i video/raw/*.webm ... video/openshell-evidence.mp4`
(the exact command is in the repo history).

## Why you need it

The award asks for a video that **shows OpenShell in action**. Your existing recording,
*Can Autonomous Microscopes Help Validate Claude Conjectures? (99.8% Alignment)*, never mentions OpenShell —
it is about the foundry, the bias fix and the flight recorder. Judged for the Spark as it stands, it shows
none of the thing being judged.

Two ways to fix that, cheapest first.

### Option A — keep your recording, add a 45-second OpenShell section (recommended)

Your current narration already sets up the problem perfectly at the top:

> "…you can't put an LLM inside the microscope control loop. So we split the system: in workshop mode,
> offline AI agents write, statistically verify and sandbox-score tiny physics skills for just 39 cents."

That sentence is the hook for OpenShell and it is already in your mouth. The new section answers the
question it raises: **sandbox-scored by what, exactly?**

Cut the new section in right after the flight-recorder beat (your line "…the safety gate catch out-of-bounds
moves before they even touch the column"), because that beat ends on exactly this subject.

Script, about 45 seconds, written to be read over `openshell-evidence.mp4`:

> "That gate lives inside my own process. So I moved it out.
>
> Here is the same AI-written skill, run twice. On the left, NVIDIA OpenShell holds the permissions. On the
> right, nothing does.
>
> The alignment has stages, and each one needs different power over the column. Coarse focus can make big
> moves. Fine correction cannot. While the final image is being scored, nothing can move at all. OpenShell
> is told the stage, so the commands that do not belong to it have no address the skill can reach.
>
> Watch the right side. It reads the hidden answer it is being graded against. It writes to /etc. It nudges
> a knob after the final image. The left side is refused every time, by policy, outside my code.
>
> Five seeds, each run twice: fifty of fifty forbidden actions blocked with OpenShell, five of forty-five
> without. And unenforced, the skill left the column worse aligned than it started — every time."

### Option B — a separate 60-second OpenShell video

Open on the clip's title card, read the script above, and end on the table. Simpler to produce, but it
loses the microscope context that makes the stakes real.

## Fixing the narration you already have

These are the places where the transcript goes wrong. Each one is a short re-record of a single sentence,
cut in over the existing picture — you do not need to re-record the whole thing.

| Where | What you said | What to say |
|---|---|---|
| Opening | "Franco Plateau Tatil" | Your name, clearly. The auto-transcript is what judges' tools will read. |
| Opening | "challenge 3.8" | "Microscopy Hackathon 3, challenge 2" |
| Opening | "bacterial tublins with 91% tublin identity and no CCT chaperonin" | Too much jargon in the first 15 seconds. Try: "beam-sensitive biology, where every wasted alignment shot burns dose you cannot get back." |
| ~0:40 | "sandbot score" | "sandbox-score" |
| ~1:10 | "focus scale", "dev seats", "fresh seeds" | "focus skill", "dev seeds", "fresh seeds" |
| ~1:30 | "snapping right to the skzer at -65.88 nanometers" | Say the real term and the number once, slowly. |
| ~1:45 | "aberidation hessen" | "aberration Hessian" |
| ~2:00 | "ranchoggrams" | "Ronchigrams" |
| ~2:20 | "every model score, every model call" | drop the stumble: "every model call and every microscope command" |
| ~2:50 | "five fage and ruminant metanome cohorts" | "five phage and ruminant metagenome cohorts" |
| ~3:00 | "18 out of the 19 accessess attestants" | "18 of 19 accessions" |
| ~3:10 | "henwoo nanos poor runs" | "Oxford Nanopore runs" |
| ~3:20 | "SH hash preits from 24 verified SSD with sits incomplete files" | Rewrite this sentence completely — it is unintelligible as transcribed. |
| ~3:30 | "the GGI acknowledgement" | whatever this is, say it in full |

Two structural notes:

- **Lead with the hook, not your CV.** The first eight seconds are the only ones every judge watches. "You
  cannot put an LLM inside a microscope control loop" is a far stronger opening line than an introduction.
- **"99.8%" in the title is doing a lot of work.** Say once, early, what the number is out of, or a judge
  reads it as marketing.

## Cuts and pacing

The transcript runs long for a hackathon video. Speed up or cut:

- The provenance-sidecar section (phage/metagenome/accessions, roughly the last 60 seconds) is the weakest
  part for this challenge and the most mangled in the narration. Cut it to one sentence, or drop it.
- The defocus-curve scrub: keep the reveal, speed the scrub to 2×.
- Any passage where you are reading numbers off the screen: the viewer can read them faster than you can
  say them. Speed those to 1.5× and keep your voice for what the picture cannot say.

A rough command for a 1.75× section with pitch-corrected audio:

```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]setpts=PTS/1.75[v];[0:a]atempo=1.75[a]" -map "[v]" -map "[a]" out.mp4
```

And to join your recording with the OpenShell clip (the clip is silent, so give it a quiet bed or your
new narration first):

```bash
ffmpeg -i part1.mp4 -i openshell-evidence.mp4 -i part2.mp4 \
  -filter_complex "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]" -map "[v]" -map "[a]" final.mp4
```

## What I could not do here

I could not open your recording. It is 10.6 MB, which is over the 10 MB limit for downloads through the
Drive connector in this session, and `drive.google.com` is not a host this machine is allowed to reach. So
the timings in the table above are estimates from the transcript's order, not from the picture, and every
cut is one you will need to make locally. ffmpeg is available here, so if you can get the file onto this
machine another way, the cuts, the speed-ups and burned-in captions can all be done for you.
