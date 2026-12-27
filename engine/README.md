# Engine: one page for any room

The apartment's `dollhouse/page.html` mixes the page's features with one home's furniture. Here they are separate, so a new room only needs a new folder.

| Path | What it is |
| --- | --- |
| `engine.html` | Everything that is the same in every room: camera, light, moving, swapping, adding, fit checks, art, layouts. |
| `rooms/<name>/room.json` | Title, description, view buttons, wall height and baseboard height. |
| `rooms/<name>/room.js` | Walls, furniture and the `ROOM` settings. The comments in the example explain each one. |
| `rooms/<name>/pics.json` | Optional. Pictures as data addresses, read in `room.js` with `photo('name')`. |
| `rooms/example/` | An invented study, drawn entirely in code. |

Git ignores every room except the example, because this repo is public and a room is usually someone's home.

## Build and test

```
cd engine
npm ci
python3 build.py rooms/example
node test.mjs rooms/example
node shot.mjs rooms/example home desk in:home eve
```

`build.py` writes `index.html` into the room's folder. `test.mjs` runs on any room, using a stand-in for saved data, and fails if furniture overlaps at the start. The tests need Chrome at `/usr/bin/google-chrome`, or its path in `CHROME`.

## Units

One engine unit is always `M` = 0.183 m, so the furniture catalogue fits every room. A room measured from video multiplies its reconstruction units by `metres per unit / M`.

## Not merged yet

`dollhouse/` still builds from its own `page.html`, so a fix to a shared feature has to be made in both places until the apartment moves to a room file.
