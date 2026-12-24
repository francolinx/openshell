// node claw/session.mjs SESSION_ID > session.jsonl : OpenClaw's own transcript for one run, exported unedited
import { DatabaseSync } from "node:sqlite"; import { zstdDecompressSync } from "node:zlib"; import os from "node:os";
const db = new DatabaseSync(process.argv[3] || os.homedir() + "/.openclaw/agents/main/agent/openclaw-agent.sqlite", { readOnly: true });
for (const r of db.prepare("select event_json, event_zstd from transcript_events where session_id = ? order by seq").all(process.argv[2]))
  console.log(r.event_json ?? zstdDecompressSync(r.event_zstd).toString());
