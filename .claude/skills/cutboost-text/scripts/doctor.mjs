#!/usr/bin/env node
// Checks what the renderer needs. Changes nothing.
import {spawnSync} from 'node:child_process';
import {findBrowser, has, loadMoves} from './lib.mjs';
let bad = 0; const line = (ok, what, fix) => { console.log(`${ok ? '✓' : '✗'} ${what}${ok ? '' : '\n    ' + fix}`); if (!ok) bad++; };
const major = +process.versions.node.split('.')[0]; line(major >= 22, `Node ${process.versions.node}`, 'Install Node 22 or newer: https://nodejs.org');
const ff = has('ffmpeg'); line(ff, ff || 'ffmpeg', 'Windows: winget install Gyan.FFmpeg · macOS: brew install ffmpeg · Linux: sudo apt install ffmpeg'); line(has('ffprobe'), 'ffprobe', 'It comes with ffmpeg');
if (ff) { const e = spawnSync('ffmpeg', ['-hide_banner', '-encoders'], {encoding: 'utf8'}).stdout; for (const [n, w] of [['libx264', 'MP4'], ['prores_ks', 'transparent MOV'], ['libvpx-vp9', 'transparent WebM']]) line(e.includes(n), `${n} (${w})`, 'Install a full ffmpeg build'); }
const b = findBrowser(); line(b, b || 'Chrome or Edge', 'Install Google Chrome, or set CUTBOOST_TEXT_BROWSER to its path'); line(true, `${loadMoves().moves.length} moves`);
process.exitCode = bad ? 1 : 0;
