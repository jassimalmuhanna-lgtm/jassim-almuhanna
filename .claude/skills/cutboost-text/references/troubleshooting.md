# When something goes wrong

| What you see | What to do |
|---|---|
| `Chrome or Edge was not found` | Install either one, or set `CUTBOOST_TEXT_BROWSER` to the full path of a Chromium browser. |
| `ffmpeg` missing | Windows: `winget install Gyan.FFmpeg` · macOS: `brew install ffmpeg` · Linux: `sudo apt install ffmpeg`. Open a new terminal after. |
| `Failed to fetch`, or the browser closes midway | Memory ran out. Close other heavy programs, then add `--workers 2`. For 4K use `--workers 1`. |
| Very slow | The browser is using the slow graphics chip. On Windows: Settings › System › Display › Graphics, add Chrome, choose High performance. Lowering `--blur` to 4 also helps. |
| Wrong colours or a black picture on a laptop with two graphics cards | Set `CUTBOOST_TEXT_GPU=low` to use the other card. |
| `No space left` | Point the temporary folder to another drive (`TMP` and `TEMP` on Windows, `TMPDIR` elsewhere) and `--out` too. ProRes is large: a 4K clip can pass 100 MB for a few seconds. |
| Transparent clip shows black | MP4 has no transparency. Export `--bg none --formats mov`. |
| The number move does nothing | `count-up` and `odometer` need a number in the text. |
| Emphasis lands on everything | Mark one word with `*stars*`. |
| A letter looks wrong in a custom font | That font has unusual Arabic joins. Use one of the four included fonts, or a move that keeps words whole (kinetic, reveal, light). |
| Studio will not export MP4 | The browser has no H.264 encoder. Use Chrome or Edge, or export PNG. |
