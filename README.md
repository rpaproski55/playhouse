# Playhouse

An interactive 3D dollhouse of a real apartment, modelled in Three.js from a phone video. This is the locked version of 27 December 2026, the base to keep building on.

[PLAYBOOK.md](PLAYBOOK.md) explains the whole method and how the code is organised.

| Path | What it is |
| --- | --- |
| `dollhouse/page.html` | The model source. Edit this one. |
| `dollhouse/build.py` | Writes `index.html`, the page to publish. |
| `dollhouse/act.mjs`, `shot.mjs`, `rec.mjs` | Browser tests and screenshots. |
| `engine/` | The same page with the apartment taken out, for building other rooms. See [engine/README.md](engine/README.md). |
| `scripts/` | The pipeline that measures a room from video. |

## Build and test

```
cd dollhouse
npm ci
python3 build.py
bash run.sh k r
```

The tests need Chrome at `/usr/bin/google-chrome`. The page loads Three.js from cdn.jsdelivr.net. Opened as a plain local file it works, but says that changes are not saved.

## What differs from the original

The repo leaves out the apartment video, photos, frames, camera reconstructions and saved layouts. `PLAYBOOK.md` still mentions some of them, along with the restore points and the earlier splat viewer. They stay in the project files.

- **Window view:** the original is a crop of the video. `city.jpg` and `city.b64` here are a drawn stand-in, so `index.html` differs from the original in that one picture. To use another picture, replace both files (`base64 city.jpg > city.b64`) and rebuild.
- **Test data:** `saved.json`, `saved_products.json` and `newlayouts.json` are made from the built-in room and the two shop sofas in `products.json`, not from anyone's saved layouts.
