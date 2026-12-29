# Scroll video: small, sharp films that follow the scroll

Turns the finished pictures of a scene into short AV1 video files that the website plays forwards and backwards with the scroll.
Nothing is rendered here: Blender makes the pictures first, and those pictures stay as the master copy.

## Result (LCG01 and LCG02, nine scenes, 2026-12-29)

| | Pictures | AV1, first settings (`ffmpeg_v001`) | AV1, setting per scene (`ffmpeg_v002`) |
|---|---|---|---|
| Computer | 123.3 MB | 31.6 MB | **14.2 MB (88% less than the pictures)** |
| Phone | 32.5 MB | 9.3 MB | **5.1 MB (84% less)** |

One full scroll on a computer downloads 13.4 MB (it was 26.4 MB). Every scene is less than 1 VMAF point below `ffmpeg_v001`.
The speeds were simulated on the owner's PC; a real phone has not been tested. H.264, for browsers without AV1, still takes about 45 MB.

## What is where

| File | What it does |
|---|---|
| `encode_scroll_video.py` | makes the videos and writes them into the scene's `manifest.json` |
| `check_quality.py` | compares two versions with the pictures: size, VMAF, weakest pictures, flicker, close-ups |
| `network_test.mjs` | scrolls the finished page at limited speeds: data used, first picture, how often the film is behind |

The player has to stay inside the website, so it is not copied here:

| File in `app/src/` | What it does |
|---|---|
| `core/loading/VideoPreloader.js` | downloads the files, looks ahead, decodes them (WebCodecs) |
| `core/rendering/FrameSequencePlayer.jsx` | picks the picture for the scroll position and draws it; `loadStart` loads a scene's start early |
| `core/loading/FrameCache.js` | keeps the pictures near the scroll position in memory |
| `experiences/build/BuildScene.jsx` | example of a scene: opens the film one screen before it is needed, calls `loadStart` three screens before |

Videos: `app/public/cinematic/<LCG>/<scene>/ffmpeg_<version>/<desktop|mobile>/<av1|h264>/c_000.ivf` and on.

## Make the video of a scene

Needs FFmpeg with libsvtav1, libx264 and libvmaf (`winget install Gyan.FFmpeg`), and Python with Pillow for the check.

1. The scene's pictures are on the website already: `manifest.json` names them for `desktop` and `mobile`, type `frames`.
2. `python encode_scroll_video.py v001 LCG03/P01-C01` (a new version name; versions are never overwritten). About 5 minutes a scene.
   With `--av1`, only the AV1 video is made again and the manifest keeps its H.264. Never use it after the pictures have changed.
3. `python check_quality.py v001 v002 LCG03/P01-C01` when there is an older version. Look at `quality.png` as well as the numbers.
4. The website plays it if the scene uses `FrameSequencePlayer`. Sections with a player of their own (`LCG03-Capabilities/Film.jsx`,
   `LCG06-Clients/Film.jsx`, `LCG08-People/Film.jsx`, `LCG09-Connectivity/Film.jsx`, `ScrollFilm.jsx`) still show pictures.

To go back to an older version, put its `pattern` and `codec` back in the manifest (see git history).
In the page address: `?codec=h264` tests the fallback, `?media=pictures` shows the pictures, `?meter` shows the data used.

`network_test.mjs` opens a hidden Chrome. Run it only when the owner asks, one at a time, and never beside a Blender render.

## Settings, and why

- **12 pictures a file.** Each file starts with a full picture, so the film can start anywhere and run both ways. 24 or 48 save only 5 to 7% and react more slowly.
- **10-bit colour**: smoother dark areas, and smaller at the same quality. The codec name in the manifest must then end in `.10`.
- **Preset 1 with quantisation matrices** (`enable-qm`): about 5% smaller than preset 2. `tune=0` and variance boost did not help.
- **A setting for each scene** (crf 34 to 41): the smallest video that stays within 0.75 VMAF points on average, and 1.25 for the weakest twentieth, of plain 8-bit AV1 at crf 26. Change `LOSS` in the script for more quality or less data.
- **VMAF needs whole-number times** (`settb`, `setpts=N`). With rounded times a picture is compared with its neighbour and wrongly scores 35 to 55.
- **VMAF misses things**: always look at dark areas and fades. In `P06-C05` the fans are softer for about two pictures while the scene fades in; the owner accepted the result.
- **Looking ahead** (`AHEAD`, `PARALLEL`): 3 to 10 files, by scroll speed and the measured time a file takes; 3 downloads at a time.

## Rules

- LCG01 and LCG02 are **locked** with `ffmpeg_v002`. Do not change these scenes or their videos unless the owner asks.
- Keep `ffmpeg_v001`: it is the owner's backup, and its H.264 files are in use.
- For the live site: a CDN with HTTP/2 or HTTP/3 and long caching for `ffmpeg_*` folders, which never change.
