# Run 6: walkthrough film quality (Recorridos 3D), 2026-12-03

Yahya's feedback was that the walkthroughs look low quality. The villa and masía films were 1080p24 at about 1.9 Mbps (3 MB each), rendered quickly at 40 spp in run 3. The casa film was 1080p24 at 2.0 Mbps.

## What changed

| Film | Before | After |
|---|---|---|
| **Villa** (`assets/walk/villa.*`) | 1080p24, 13.4 s, 40 spp Cycles, OptiX denoise, no motion blur, overcast grey light, 1.92 Mbps / 3.2 MB | **2560×1440 @ 30 fps**, 4 shots / 18.5 s, 128 spp adaptive, OIDN, motion blur. The bitrate is in the automatic table below. |
| **Masía** (`assets/walk/masia.*`) | 1080p24, 13.4 s, 40 spp, 1.82 Mbps / 3.1 MB | **2560×1440 @ 30 fps**, 3 shots / 12 s, 64 spp adaptive (cut from 128 to fit the time budget), OIDN, motion blur. The bitrate is in the automatic table below. |
| **Casa** (`assets/casa/casa.*`) | 1080p24, CRF 23 capped 2 Mbps: 1.98 Mbps / 5.2 MB | Same Cycles frames, re-encoded at H.264 CRF 19 (preset slow): **6.26 Mbps / 16.3 MB**. VP9 at 5.2 Mbps / 13.5 MB. New 720p phone cut at 2.9 Mbps / 7.5 MB. Deployed in `4745f5d`. |

The casa was **not re-rendered**. Its frames come from the realestate-3d flagship scene: 1080p at 48 spp, already the most photoreal of the three. A 1440p, 128 spp re-render takes ~20 s/frame × ~500 frames (about 3 h of GPU), which is over the budget for this run. The visible problem in the casa film was the 2 Mbps encode (blocking in the dusk gradients and foliage). See `site-review/run6/casa-encode-t3.jpg` and `-t15.jpg` (100 % crops, same frames).

## Render settings (villa, masía): `tools/blender/cinema.py --film`

- Cycles on the GPU (OptiX/CUDA), 2560×1440, 30 fps. Adaptive sampling: 128 spp max for villa and 64 for masía, with a noise threshold of 0.008 and 32 min samples. Indirect clamp at 6.
- Denoiser: **OpenImageDenoise** with albedo + normal guiding passes, prefilter ACCURATE, run on the GPU.
- **Motion blur** (shutter 0.5). The camera is keyframed on every frame (plus one either side) so Cycles blurs the real motion.
- **Camera:** a smooth Bezier path for position and target, with smootherstep easing (zero velocity/acceleration at the ends) blended with 30 % linear so the 0.5 s crossfades never sit on a dead stop. Two-point perspective (verticals stay vertical). Rendering each frame from keyframes gives no jitter.
- **Colour:** AgX with the "Medium High Contrast" look.
- **Lighting fixes:** the grey "belfast sunset" sky that made run 3 look flat is gone. Villa uses a late-afternoon sun (warm, low, sharp shadows) under the partly cloudy blue CC0 sky. Masía uses a lower golden sun under the same sky, with its festoon bulbs and lamps on.
- **Scene fixes:**
  - Texture tiling is denser in the Cycles pass only: stone 1.7×, terracotta 1.5×, oak 2.2×, deck 1.4×, plaster/render/pavers/gravel/roof 1.3–1.6×. Stones and tiles now read at real size, not stretched.
  - Low-frequency colour variation hides texture repeats.
  - The bare masía porch now has 3 CC0 lanterns with warm candle lights on the long table and 3 CC0 potted trees (Poly Haven Lantern_01, pachira_aquatica_01).
  - The flat, empty villa living-room interior shot is replaced by a low terrace shot across the pool to the open living room.
- **Shots:**
  - Villa: entrance path approach, side glide along the pool, low terrace across the pool, aerial arc.
  - Masía: aerial arc over the courtyard, courtyard dolly under the festoon lights, porch with the dressed table.
- **GPU etiquette:** `tools/film6_render.sh` runs one Blender per shot under `flock ~/Documents/ai-jobs/claude-team/gpu.lock`, so the lock is released between shots. Before each shot, and before every frame inside Blender, it waits while a game runs, matched by EXACT process name: `pgrep -x -i 'cs2|gamescope|dota2|ShadowOfMordor.*|reaper'` (`reaper` is Steam's per-game launcher process). It is niced and resumable.

## Encoding: `tools/encode_film6.sh`

- Shots are joined with 0.5 s crossfades, with a 0.4/0.5 s fade at the loop seam.
- Master: `media-src/masters/<scene>-1440p30-master.mp4` (H.264 CRF 14, preset slow; not in git).
- Web: `<scene>.mp4` (H.264 1440p, CRF 19, preset slow, capped 12 Mbps, faststart, GOP 2 s) and `<scene>.webm` (VP9 2-pass, CRF 30, ≤10 Mbps).
- Phones: `<scene>-m.mp4` / `-m.webm` (1080p, CRF 21 / VP9 CRF 33).
- Posters: `<scene>-film.webp` (1920) and `-film-800.webp`, both the film's first frame, so the switch from poster to video is seamless.

## Pages (Recorridos 3D only; Webs 3D untouched)

- Villa and masía film cards use the new poster (srcset 800/1920) and `data-src-m` for the 1080p phone cut.
- The casa hero and casa card on Recorridos, and the casa card on the home page, got `data-src-m` (720p). The casa asset is shared, and without this, phones on the home page would have downloaded the bigger file.
- `site.js`: in-view films pick `data-src-m` on screens ≤900 px or with Save-Data. They still use `preload="none"`, load only when 35 % visible, take the WebM where VP9 plays, and the lazy `<img>` is the poster. I left out a `poster` attribute on `<video>` because browsers fetch it eagerly, which would defeat the lazy image.
- Copy updated: "renderizados en Blender Cycles, hasta 1440p y 30 fps"; tech list "Vídeos de hasta 1440p (más ligeros en el móvil)".
- Cache-busting is automatic (`tools/build.py` puts a content hash on every asset URL, including `data-src*` and `srcset`).
- Fictional scenes only. Nothing from templates/regional/, tests/jobs/ or secrets was touched.

## Stills: `site-review/run6/`

- `casa-encode-t3.jpg`, `casa-encode-t15.jpg`: casa, old vs new encode, 100 % crops.
- `villa-before-after-{1,2,3}.jpg`, `masia-before-after-{1,2,3}.jpg`: run-3 film frame (left) vs run-6 film frame (right) at similar moments, both scaled to 1280×720.
- `villa-new-100pct-crop.jpg`, `masia-new-100pct-crop.jpg`: 100 % crop of a new 1440p frame.

## Deploy / timeline

- 16:16 start; 16:20 villa render started; 16:27 casa re-encode deployed (`4745f5d`, qa4 passed).
- 18:55 villa frames done (600 frames); 18:59 **villa deployed** (`0489482`, qa4 passed, live URL 200): 12.4 Mbps / 28.7 MB H.264 1440p30, VP9 9.96 Mbps / 23.0 MB, phone 1080p 6.2 Mbps / 14.3 MB (was 1.9 Mbps / 3.2 MB).
- 18:55 masía render started at ~7.5 s/frame (390 frames), so ETA ~19:45, with the automatic deploy ~19:50.
- Villa took ~11–18 s/frame (foliage and the aerial are heavy), longer than the 6 s/frame test frames suggested. To limit the overrun, masía was cut to 64 spp and 12 s.
- Villa and masía are deployed by `tools/run6_finish.sh` (encode, stills, page patch, build, qa4, `git pull --rebase`, commit own files, push), which runs unattended as soon as each scene's frames are done. Logs: `media-src/run6-finish-{villa,masia}.log`. If qa4 fails it does not commit.
- **Time budget:** masía finishes about 30–35 min after the 3 h mark (estimated ~19:50 deployed). The session itself ends at 3 h, which is why the finish is automated.

## Left for Yahya

- Check the live Recorridos 3D page after both automatic deploys. `git log` should show "Run 6: villa …" and "Run 6: masia …" commits. If one is missing, its `media-src/run6-finish-*.log` says why (QA fail or push conflict). Re-running `tools/run6_finish.sh <scene>` is safe.
- Optional, ~3 h GPU: re-render the casa film at 1440p/128 spp from the flagship (in `tools/casa_render.sh`, change `--w 1920 --h 1080 --samples 48` to `--w 2560 --h 1440 --samples 128` and point the frames at a new folder), then re-encode it with `CRF=19 MAXR=10M tools/encode_films.sh casa`.
- Optional: masía at 128 spp (`SPP=128 tools/film6_render.sh masia` after deleting `media-src/cine6/masia/f*`), about 1.5 h of GPU.

### masia encode (2026-12-03 19:43, automatic)

```
media-src/masters/masia-1440p30-master.mp4        106.2 MB  70.82 Mbps  2560,1440,30/1
src/static/assets/walk/masia.mp4                   18.0 MB  12.03 Mbps  2560,1440,30/1
src/static/assets/walk/masia.webm                  14.9 MB   9.93 Mbps  2560,1440,30/1
src/static/assets/walk/masia-m.mp4                  8.9 MB   5.96 Mbps  1920,1080,30/1
src/static/assets/walk/masia-m.webm                 7.0 MB   4.66 Mbps  1920,1080,30/1
duration 12.0 s
```

## Run 8 (2026-12-03 ~19:50)

- **Masía check:** origin/main did NOT have the masía commit. The automatic `run6_finish.sh masia` stopped at qa4 because Run 7's build needs trilingual `[[es‖ca‖en]]` markers and the masía film alt text had only es‖ca (the ref 404s in the log were a stale site/ from the failed build). Fixed the alt text (also in `tools/run6_page.py`), rebuilt, qa4 PASSED (36 pages x 2 widths, 155 URLs), committed `583e7a1` and pushed (no force). Masía film live: 1440p30, 12.0 Mbps H.264 / 9.9 VP9 / 1080p phone cut.
- **Casa 1440p/128 spp re-render:** `tools/casa_render8.sh` (shots 492-659, 288-491, 804-959 = 528 frames, 24 fps, 2560x1440, 128 spp) writes to `media-src/casa/video/frames1440` (new folder, via `CASA_FRAMES` in `tools/blender/casa_video.py`; game guard now also matches `reaper`). It runs per shot under `flock gpu.lock`, niced, resumable.
  **Status: queued, not rendered.** The GPU lock is held by another team job (`apps-run/tools/fl_eval27.sh`), so Blender is waiting on the lock. Nothing has rendered yet. Log: `media-src/casa8-render.log`; the final line is `CASA8_ALL_DONE`.
- **Still to do when frames are done (~3 h GPU):** encode with the casa shots from `frames1440` at `CRF=19 MAXR=10M` (`encode_films.sh casa` needs its `C=` frames path and the 1920 scale changed to 2560:1440 and the first-frame numbers kept as is), keep the 720p `casa-m` cut, then build, qa4, `git pull --rebase`, push. Not done in this run.
