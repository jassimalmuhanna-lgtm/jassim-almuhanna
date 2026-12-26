#!/usr/bin/env node
// node scripts/list.mjs [words] [--group arabic] [--json] · --write rebuilds references/catalog.md
import {writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {args, loadMoves, ROOT} from './lib.mjs';
const o = args(process.argv.slice(2)), TM = loadMoves(), KIND = {in: 'entrance / exit', mark: 'emphasis', seq: 'whole clip', loop: 'loop'};
if (o.write) {
  const md = ['# Every move', '', `${TM.moves.length} moves: what each one looks like, in English and Arabic. The live version, where every move plays, is \`guide.html\`. Use the id with \`--move\`. Entrances also work as \`--out-move\` (played backwards), emphasis moves as \`--mark\`, loops as \`--loop\`.`, ''];
  for (const [g, ar, en] of TM.groups) { md.push(`## ${en} · ${ar}`, '', '| # | id | Name | How it looks | Best for | Seconds |', '|---|---|---|---|---|---|'); for (const m of TM.moves.filter(m => m.group === g)) md.push(`| ${m.n} | \`${m.id}\` | **${m.en}**<br>${m.ar} | ${TM.about[m.id].lookEn}.<br>${TM.about[m.id].look}. | ${TM.about[m.id].useEn}<br>${TM.about[m.id].use} | ${m.fit ? 'follows the text' : m.d} |`); md.push(''); }
  writeFileSync(join(ROOT, 'references/catalog.md'), md.join('\n')); console.log('references/catalog.md'); process.exit();
}
const q = o._.join(' ').toLowerCase(), L = TM.moves.filter(m => (!o.group || m.group === o.group) && (!q || [m.id, m.ar, m.en, m.group, ...Object.values(TM.about[m.id])].some(s => s.toLowerCase().includes(q))));
if (o.json) console.log(JSON.stringify(L.map(({fn, fit, ...m}) => ({...m, ...TM.about[m.id]})), null, 1)); else { for (const m of L) console.log(`${String(m.n).padStart(3)}  ${m.id.padEnd(18)} ${m.group.padEnd(9)} ${KIND[m.kind].padEnd(16)} ${m.en} · ${m.ar}: ${TM.about[m.id].lookEn}`); console.log(`${L.length} moves`); }
