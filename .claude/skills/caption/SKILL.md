---
name: caption
description: "كابشن" skill. Make a fast Arabic kinetic-typography reel (1080x1920): moving words, nice transitions and type, fully in code, free (no credits). Use whenever Jassim says "كابشن حلو", "كابشن متحرك", "caption", "كتابة حلوة بحركات وانتقالات", or asks for a reel of moving Arabic words. Works for JLab (brand "jlab") and Kookh Roza (brand "roza"); ask which if unclear.
---

# كابشن (Caption)

One JSON script → one vertical MP4 with sound. Free: HTML + Playwright + ffmpeg + procedural SFX.
Trigger phrase from Jassim: **"كابشن حلو"**.

## Before you start
Ask Jassim, one question at a time with options (per CLAUDE.md): which brand (JLab or Kookh Roza), the topic, the hook line, and the call to action. Never invent prices, offers or stats. Never mix the two brands.

## Brands (set `"brand"` in the script)
- `jlab`: navy/orange/cream, animated JLab logo, handle @jlab.bh, energetic (bpm 120). Projects in `jassim/jlab/captions/<name>/`.
- `roza`: dark teal/peach/mint/cream, round Kookh Roza logo, handle @rozahut.bh, calmer (bpm ~96), warm Gulf words for mums. Projects in `kookh-roza/captions/<name>/`.

## Make a video
1. Create the project's `script.json` (copy a demo: `jassim/jlab/captions/demo-carwash/` or `kookh-roza/captions/demo-gift/`).
2. Preview (fast, half size): `node .claude/skills/caption/engine/render.mjs <project-folder> --preview`
3. Look at frames (`ffmpeg -i ...-preview.mp4 -vf fps=2,scale=200:-1,tile=8x5 -frames:v 1 sheet.jpg`), fix, then final render without `--preview`.
4. Optional voice: put `voice.wav` in the project folder (Gemini TTS, male voice Fenrir) and it is mixed in automatically.

## Script
Top level: `name`, `brand` (`jlab` | `roza`), `handle` (brand default), `bpm` (beat speed, default 120), `beat` (0 = no beat), `posterAt` (seconds).
Each scene has `type`, `dur` (seconds), `theme` (`light` | `dark` | `ink`), `tag` (small header label).
`head` is the headline; wrap words in `*stars*` to put them in the accent box (`*من تركيا*` works).

| type | what moves | fields |
|---|---|---|
| `hook` | big word slams in on an orange box | `head`, `word`, `chips` (number, optional) |
| `cut` | hard cuts between words + edit timeline | `head`, `words` [..], `final`, `hold` (s per word) |
| `stretch` | Arabic kashida stretches the word | `head`, `word` with `\|` where it stretches, e.g. `"تلمـ\|ـع"`, `max`, `label` |
| `morph` | shape turns into another | `head`, `from`, `to` (labels), `shapeFrom`/`shapeTo`: card, heart, circle, star |
| `camera` | viewfinder; lens grows to fill screen | `head`, `inner` (word in lens), `label` |
| `counter` | number counts up | `head`, `from`, `to`, `suffix`, `decimals`, `strike` (old number), `label` |
| `chapter` | big "02" interstitial | `num`, `label`, `kicker` |
| `outro` | brand logo + handle + pills | `pills` [..], `handle` |

Tips: 2.5–3 s per scene; alternate light/dark; keep head lines 2–3 words; `stretch` needs letters that join on both sides of `|`.

## Files
- `engine/index.html` — all scene types, one deterministic `seek(t)`.
- `engine/render.mjs` — frames → MP4, then sound.
- `engine/sfx.py` — ticks, cuts, pops, whooshes, risers, hits + light beat (numpy).
- `engine/assets/jlab-logo-frames/` — JLab logo animation (from `jassim/jlab/brand/jlab-logo-anim-3s.mp4`).
- `engine/assets/roza/logo.png` — Kookh Roza round logo (cut from `kookh-roza/kookh-roza-brand-intro.png`).
- Add a brand: one entry in `BRANDS` at the top of the script in `engine/index.html`.
