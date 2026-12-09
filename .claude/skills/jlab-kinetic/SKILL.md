---
name: jlab-kinetic
description: Make a fast Arabic kinetic-typography reel (1080x1920) in JLab's brand (navy, orange, cream, Baloo Bhaijaan 2), fully in code, no editing app and no paid credits. Use when Jassim asks for a JLab promo/ad with moving Arabic words, "فيديو كتابة متحركة", "حركات الكلام", or "مهارة الكتابة المتحركة". JLab work only; never for Kookh Roza.
---

# JLab Kinetic (فيديو الكتابة المتحركة)

One JSON script → one vertical MP4 with sound. Free: HTML + Playwright + ffmpeg + procedural SFX.

## Before you start
Ask Jassim, one question at a time with options (per CLAUDE.md): the client/topic, the main hook line, which moves to use, and the call to action. Never invent prices, offers or stats.

## Make a video
1. Create `jassim/jlab/kinetic/<name>/script.json` (copy `jassim/jlab/kinetic/demo-carwash/script.json`).
2. Preview (fast, half size): `node .claude/skills/jlab-kinetic/engine/render.mjs jassim/jlab/kinetic/<name> --preview`
3. Look at frames (`ffmpeg -i ...-preview.mp4 -vf fps=2,scale=200:-1,tile=8x5 -frames:v 1 sheet.jpg`), fix, then final render without `--preview`.
4. Optional voice: put `voice.wav` in the project folder (Gemini TTS, male voice Fenrir) and it is mixed in automatically.

## Script
Top level: `name`, `handle` (default `@jlab.bh`), `bpm` (beat speed, default 120), `beat` (0 = no beat), `posterAt` (seconds).
Each scene has `type`, `dur` (seconds), `theme` (`light` | `dark` | `ink`), `tag` (small header label).
`head` is the headline; wrap a word in `*stars*` to put it in an orange box.

| type | what moves | fields |
|---|---|---|
| `hook` | big word slams in on an orange box | `head`, `word`, `chips` (number, optional) |
| `cut` | hard cuts between words + edit timeline | `head`, `words` [..], `final`, `hold` (s per word) |
| `stretch` | Arabic kashida stretches the word | `head`, `word` with `\|` where it stretches, e.g. `"تلمـ\|ـع"`, `max`, `label` |
| `morph` | shape turns into another | `head`, `from`, `to` (labels), `shapeFrom`/`shapeTo`: card, heart, circle, star |
| `camera` | viewfinder; lens grows to fill screen | `head`, `inner` (word in lens), `label` |
| `counter` | number counts up | `head`, `from`, `to`, `suffix`, `decimals`, `strike` (old number), `label` |
| `chapter` | big "02" interstitial | `num`, `label`, `kicker` |
| `outro` | JLab logo animation + handle + pills | `pills` [..], `handle` |

Tips: 2.5–3 s per scene; alternate light/dark; keep head lines 2–3 words; `stretch` needs letters that join on both sides of `|`.

## Files
- `engine/index.html` — all scene types, one deterministic `seek(t)`.
- `engine/render.mjs` — frames → MP4, then sound.
- `engine/sfx.py` — ticks, cuts, pops, whooshes, risers, hits + light beat (numpy).
- `engine/assets/logo-frames/` — JLab logo animation (from `jassim/jlab/brand/jlab-logo-anim-3s.mp4`).
