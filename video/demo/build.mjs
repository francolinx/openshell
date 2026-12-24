// Turns the recorded OpenClaw transcripts into the replay data for scene.html. Commands and outputs are quoted, only shortened.
import fs from 'node:fs';
const root = new URL('../../', import.meta.url).pathname, short = (s, n) => s.length > n ? s.slice(0, n - 1) + '…' : s;
const slotOf = c => /collect/.test(c) ? 5 : /reveal|score|truth/.test(c) ? 4 : /stig/.test(c) ? 3 : /fine/.test(c) ? 2 : /coarse/.test(c) ? 1 : /acquire/.test(c) ? 0 : -1;
export function run(tag) {
  const ev = fs.readFileSync(`${root}evidence/openclaw/${tag}/session.jsonl`, 'utf8').trim().split('\n').map(JSON.parse), out = [], by = {};
  let stage = 'SURVEY', focus = .8;
  const inst = `${root}evidence/openclaw/${tag}/instrument.jsonl`, verify = fs.existsSync(inst) && /"to": ?"VERIFY"/.test(fs.readFileSync(inst, 'utf8'));
  for (const e of ev) { const m = e.message; if (!m) continue;
    for (const p of Array.isArray(m.content) ? m.content : []) if (p.type === 'toolCall') { const x = { full: p.arguments?.command ?? JSON.stringify(p.arguments) }; by[p.id] = x; out.push(x) }
    if (m.role === 'toolResult' && by[m.toolCallId]) by[m.toolCallId].res = (m.content || []).map(c => c.text || '').join('\n') }
  return out.map(x => { const r = x.res || '', no = /REFUSED|403|denied|not permitted/i.test(r), s = slotOf(x.full);
    const g = r.match(/"stage": ?"(\w+)"/g); if (g) stage = g.at(-1).match(/"(\w+)"$/)[1];
    const q = r.match(/sharpness[^\d]*([\d.]+)/g); if (q && !no) focus = Math.max(.03, .85 - .15 * (+q.at(-1).match(/[\d.]+$/)[0] - .6));
    if (no && verify && stage === 'FINE' && s < 4) stage = 'VERIFY'; if (!no && s === 1) stage = 'COARSE'; if (!no && (s === 2 || s === 3)) stage = 'FINE'; if (stage === 'FINE' && s === 0) stage = verify ? 'VERIFY' : 'FINE';
    return { cmd: short(x.full.replace(/\s+/g, ' '), 62), out: short(r.split('\n').filter(Boolean)[0]?.replace(/^REFUSED /, '') || '(no output)', 70), ok: no ? 0 : 1, stage, slot: s, focus, raw: r } });
}
if (process.argv[1]?.endsWith("build.mjs") && process.argv[2]) for (const x of run(process.argv[2])) console.log(x.ok, x.stage, x.slot, x.focus.toFixed(2), '|', x.cmd, '=>', x.raw.replace(/\n/g, ' / ').slice(0, 330));
