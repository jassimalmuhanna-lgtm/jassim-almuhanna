---
name: cutboost-text
description: CutBoost Text, the free text animation skill. Turns a sentence into a finished high-resolution text video (up to 4K, 60 fps, real motion blur) with 120 moves in 9 groups, built for Arabic first (joined letters, kashida, dots, right-to-left) and equally good in English. Makes titles, hooks, captions from an SRT, kinetic typography sequences, seamless loops, transparent overlays for CapCut / Premiere / After Effects, and lays text straight over an existing video. Runs on the user's own computer with Chrome and ffmpeg, no account. Use when the user asks to animate text, wants a text intro, title, kinetic typography, a caption or word effect, names a move, mentions CutBoost Text / كت بوست تكست, or says "حرك النص", "حركة نص", "نص متحرك", "انترو نصي", "عنوان متحرك", "كابشن متحرك", "اكتب على الفيديو", "تأثير كتابة", "كشيدة", "أبرز الكلمة", "animate this text", "text animation", "kinetic typography", "animated captions", "title animation".
---

# CutBoost Text

A free skill by CutBoost. One command turns words into a finished video. The skill folder is the folder that holds this file (in Claude Code:
`${CLAUDE_SKILL_DIR}`); run the commands from it. Reply in the user's language.

## Prepare (first use only, do it yourself)

Run `node scripts/doctor.mjs`. If everything is there, say nothing and go on. If something is missing it prints the fix (it needs
Node 22+, ffmpeg and Chrome or Edge): tell the user in one plain line what is missing and why, and ask before installing a program
on their computer. There is nothing to `npm install`. Never explain the technical parts unless the user asks.

## Make a video

```
node scripts/render.mjs --text "حوّل *كلمتك* إلى حركة" --move kashida-stretch --out "<user's folder>" --name title
```

1. **Words.** Use the user's exact words. Put `*stars*` around the one word that matters; `\n` forces a line break.
   One idea per scene, about 2 to 6 words. Split longer text into scenes with `--plan`.
2. **Move.** If they named one, find it with `node scripts/list.mjs <word>` (Arabic or English). If not, choose from the
   table below; do not ask. What each move looks like and
   what it suits, in Arabic and English, is in `references/catalog.md`.
3. **Check one frame first.** Add `--still 1.2`, open the PNG and look: words complete, nothing cut off, colours readable.
4. **Render**, then give the user the file path. Offer one alternative move, not a list.

| The user wants | Use |
|---|---|
| A strong hook | `stamp` `kashida-stretch` `zoom-blur` `beat-cuts` |
| Calm, premium | `soft-focus` `rise-words` `light-sweep` `tracking-in` |
| Arabic character | `kashida-stretch` `join-letters` `dots-drop` `pen-write` `manuscript` `star-pattern` |
| Tech, AI | `decode` `hologram` `glitch` `scan-rows` `fluted-glass` |
| Playful | `letter-pop` `jelly` `slot-machine` `letter-rain` `spring-line` |
| Depth | `extrude-turn` `cube-turn` `fly-through` `parallax-dolly` |
| Numbers | `count-up` `odometer` (the text must hold a number, such as "*120* عميل") |
| Speech, captions | `karaoke` `caption-pop` `word-by-word`, or `--srt` |
| One word emphasised | `--mark highlighter` `circle-scribble` `box-snap` `underline-swoosh` |
| A background that keeps moving | `--loop shimmer --cycle` (any move of the loop group) |

## Options that matter

- **Exit:** `--out-move same` (default) plays the entrance backwards; name another entrance, or `none` to stay.
- **Layers:** an entrance, a `--mark` on the starred word and a `--loop` can run in the same clip.
- **Size:** `--size 9:16|16:9|1:1|4:5`, `--res 1080|1440|2160`. Use 2160 for 4K. Default is 60 fps.
- **Look:** `--look solid|gradient|metal|gold|neon|sticker|block|outline`, `--ink`, `--accent`, `--bg`.
- **Font:** `--font plex|cairo|tajawal|readex`, or the name of a font installed on the computer.
- **Transparent overlay:** `--bg none --formats mov` for Premiere, After Effects and Final Cut; `webm` for the web.
  For CapCut try the mov first. MP4 cannot be transparent.
- **Over a video:** `--video clip.mp4 --at 1.5 --y .72 --scale .7`. The sound is copied as it is; the original is not changed.
- **Captions:** `--srt file.srt --video clip.mp4 --moves caption-pop,rise-words`.
- `node scripts/render.mjs --help` lists everything.

## Several scenes in one film

```json
{"bg": "stage", "accent": "#C6FF3D", "scenes": [
  {"text": "النص *وحده* لا يكفي", "move": "stamp", "mark": "strike-out", "dur": 2.4},
  {"text": "خلّيه *يتحرك*", "move": "kashida-stretch", "out": "zoom-blur", "dur": 2.6},
  {"text": "ذهب *خالص*", "move": "light-sweep", "look": "gold", "font": "cairo", "dur": 2.8}
]}
```

`node scripts/render.mjs --plan film.json --res 2160`. In a plan the exit is `out`. Anything set at the top applies to every
scene. Scenes run one after another unless a scene has its own `at` (seconds).
Vary the groups from scene to scene, keep one accent colour, and let the last scene rest: `"out": "none"`.

## Rules

- Never respell, translate or shorten the user's words without saying so.
- Leave reading time: about 0.35 s a word after the entrance lands.
- The video has no sound of its own (except with `--video`). Say so if the user expects music.
- Rendering is heavy: run one render at a time. 4K is roughly four times slower than 1080p.
- If something fails, read `references/troubleshooting.md` before trying again.

## The guide and the studio

`guide.html` opens with a double click and shows all 120 moves playing live, each with its name, how it looks, when to use it and the
sentence to say. Point to it when the user asks "what moves are there?" or "what does X look like?"; for one move, answer from
`references/catalog.md`.

`studio.html` opens with a double click: every move plays live, the user types their words, picks, and exports MP4 or a PNG
sequence. Point to it when they want to browse. Its "copy request" button gives them a sentence to paste to you.
