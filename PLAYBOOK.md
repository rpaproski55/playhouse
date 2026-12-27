# Dollhouse playbook

For a Claude repeating the apartment dollhouse for another room or home. The plain-language version is the doc "How we made the apartment dollhouse".

**The method:** video gives camera positions; camera positions give measurements and straight-on reference pictures; every object is then modelled by hand in Three.js and compared with the same frames. Nothing is converted from footage except the window view, a crop of a frame.

## Where things are

| Path (under `apartment-model/`) | What it is |
| --- | --- |
| `../IMG_7103.MOV` | Source video: 55 s, 1080p, 30 fps, HDR (HLG) |
| `sfm-both-rooms.tar` | `sparse/0` living area and `sparse/1` bedroom (raw), plus `ds/sparse/0` (living area, leveled and undistorted) |
| `training-data/` | Undistorted living-area frames, masks and cameras, as tar parts: `cat *.part-* > x.tar` |
| `scripts/` | Measuring pipeline, with `R.npy` (wall-alignment rotation) and `pairs.txt` |
| `dollhouse/page.html` | **The model source. Edit this one.** |
| `dollhouse/build.py` | Inlines `city.b64` (the window view as text) and writes `index.html`, the file to publish. Saving a JPEG to the project folder adds data to it, so `city.jpg` there is for viewing and tests only |
| `dollhouse/shot.mjs`, `act.mjs`, `cams.json` | Screenshot and interaction tests |
| `dollhouse/run.sh` | Runs several `act.mjs` tests at once: `bash run.sh k l e` |
| `restore-points/` | Known-good copies, each with its own `RESTORE.md` |
| `backups/` | Older copies of the saved layouts alone |
| `viewer-src/` | The earlier splat viewer. Not part of this method |

The scripts were written for one run. They expect `~/work`, and several have `sparse/0`, `/root/work` or frame numbers written in. Adjust those for a new room.

## Order of work

1. **Frames.** Tone-map HDR to a normal bt709 video with ffmpeg, then `sel.py video outdir`: it keeps the sharpest frame in each group of 5. The exact ffmpeg command was not saved.
2. **Camera positions.** `sfm.py` (pycolmap 4.2.1, CPU). It matches neighbouring frames, plus every fifth frame against every other fifth. `an.py` reports how many frames were placed and in how many pieces.
   - Result here: 331 of 332 placed, in two pieces (238 + 93), reprojection error 0.60 and 0.62 px.
3. **Level.** The first half of `prep.py` finds the floor, sets it to y=0 with +Y up, and undistorts. Output goes to `~/work/living`; later scripts read `~/work/ds` laid out as `images/ masks/ sparse/0/`, so rearrange it.
4. **Mask people (optional).** `mask2.py`, a person detector then a segmenter. The mask half of `prep.py` was poor; do not use it. Masks only matter here because `ortho.py` leaves masked pixels out. With an empty room, use all-white masks.
5. **Align to the walls.** `plan.py` finds the rotation that squares the walls to the axes (13 degrees here), saves `R.npy` and draws a top-down plan.
   - **For a new room, use `square.py` instead of the floor fit in step 3 and the rotation here.** It levels and squares the room from straight edges in the pictures. On a second room the floor fit was about 4 degrees off, because furniture hid most of the floor. You still set the floor height and which wall faces which way.
6. **Measure.** `pick.py`:
   - `P(frame,u,v,y=0)` intersects a pixel with the floor; use `x=` or `z=` for a wall plane.
   - `tri((frame,u,v),...)` finds a point seen in several frames and returns its error.
   - Pixels are in half-resolution coordinates (960x540). `p1.py` and `p2.py` show the picks used.
7. **Straight-on pictures.** `ortho.py` and `tex.py` flatten a wall or furniture front into one picture from many frames. Highest-value step for getting furniture right. It only works for flat things: anything in front of the plane smears.
8. **Model** in `page.html`, in reconstruction units.
9. **Compare.** `shot.mjs f36 f110 f150 f186 f216` renders from the real camera positions in `cams.json`. Put each beside its frame, fix the largest mismatch, repeat.
10. **Finish** the outside look, run both tests, build, publish.

## How page.html is organised

- `M` = metres per unit (0.183, checked against the bed). `H` = wall height (15.3 units, from the bedroom photos). A real width changes only `M`: `M = real metres / units`. The TV stand is 7.35 units wide.
- `fp` = floor outline. `wall(a, b, inwardNormal, openings, deco)` = one wall with its openings and fixed details.
- `item(name, note, x, z, rotation, build)` = one object: a group with its origin on the floor at its centre. Being an `item` is what makes it clickable, movable and resettable.
- `cut()` hides a wall when the camera is behind it.
- Fabric, wood, rug and floor are canvas textures drawn in code, so the page stays small (about 200 KB with all the editing features).
- `window.__d` exposes the scene for tests.

## Measured or judged

- **Measured:** wall lines, openings, position and main size of larger furniture.
- **Scale:** first estimated from desk and counter heights, then supported by the bed's listed size. No tape measure has confirmed it.
- **By eye:** curves, thicknesses, legs, colours, materials, lighting. The frame comparison was also by eye.
- **Guessed:** living-area ceiling height (assumed equal to the bedroom), sofa back, parts of the balcony.

## Skip

- **Splat training (Brush, 30,000 steps, on the Mac).** The dollhouse uses none of it. Its quality score was fine (PSNR 30 dB), but it looks ragged from outside and is not separate objects. Only for photo-like walk-throughs.

## Traps

- One photo or video has no absolute scale. Ask for one real width early.
- Walls need both an inward normal and correct opening direction. The first bedroom door swung the wrong way.
- Tall items near a wall can block the outside view. Put them in that wall's `deco` group so they hide with it, as the pantry does.
- Glass needs very low opacity and must be hidden during ambient occlusion, or it turns milky.
- First guesses at wood were too red and the rug too cartoonish. Compare colours with frames.
- Shadows update on request: call `relight()` after moving anything.
- `shot.mjs`: run `home`, `eve` and `in` separately from the `f*` views, which change the camera for good.
- The cloud machine cannot reach cdn.jsdelivr.net. The tests serve the same `three@0.180.0` from npm.
- Tests use software rendering, so they say nothing about speed on a real device.

## Privacy

The footage is of someone's home. Do not model people, redraw anything handwritten or personal (the calendar), and keep published pages private to the owner.

## The bedroom, and how a second room joins

Scripts are in `scripts/bedroom/`, in this order: `join.py`, `setup.py`, `m1.py`, `m2.py`, `reg.py`, `pose2.py` (`pk.py` is the measuring helper).

- **Joining:** `join.py` finds points that both reconstructions saw (living-room window, doorway) and solves scale, rotation and position. 50 shared points agreed, median error 0.07 units (about 1.4 cm). Saved in `sim.npz`. No manual alignment was needed.
- **Photos:** `reg.py` places a photo by matching it to video frames (one night photo: 76 matched points). `pose2.py` places the daytime photo from six hand-picked points, 2.3 px average error. Render `shot.mjs p0` or `p2` beside the photo to compare.
- **Dividing walls** carry `low:1`: they shrink to a low kerb outside the Living area view so they do not hide the bedroom. `rooms` holds the camera for each view.
- **Wall-mounted items** use `onWall(wall, item(...))`: they hide with the wall and cannot be dragged along the floor.
- `drape()` lays cloth over a box and lets the rest hang. `userData.frame` overrides the size label when cloth would inflate it.
- **Guessed:** closet front (only its edge is visible). The ceiling height, 15.3 units, comes from two photos that gave about 15.2 and 16.

## Scale check

The bed is a queen IKEA MALM (confirmed by the owner). Listed size: 168 x 211 cm, footboard 38 cm. Measured in the model: 9.0 x 11.8 units, footboard 2.1. That gives 0.187, 0.179 and 0.181 m per unit, average 0.182, so `M=0.183` stays. It applies to both rooms because they share points. The headboard measures about 79 cm, not the listed 100 cm, so it may be an older, lower version; it was not used for scale. The TV stand (about 135 cm) is still an estimate.

## Customising

**Art is built.** Code sits under the `art` heading in `page.html`:

- `newArt(name, note, texture, aspect, width, frame)` makes a piece; `place(piece, wall, u, y)` puts it on a wall. `u` runs along the wall, `y` is the bottom edge; below 0.9 it leans on the floor. It returns false over a window or door.
- Walls with `noart:1` (kitchen, closets, electrical panel) take no art. `wall.busy` lists taken areas, used only when choosing a spot for a new piece.
- `gallery` lists the ready-made pieces. Swap `art1` and `art2` for real photos of the two paintings when they arrive.
- Inside a room, Move affects art only. From outside it moves furniture too.
- Art tests: `node act.mjs a`, `b`, `c`, `d` (d saves phone screenshots).

**Furniture and saving are built.** Code sits under `furniture catalogue` and `editing` in `page.html`:

- `CAT` is the catalogue: `{k: kind, name, note, build, top, front, frame}`. Add a piece by adding one entry; it then appears under Add, and under Swap for every piece of the same `k`. `top` is the height a TV can stand on. `front:-1` means it faces -z. Originals are in there too as `o-...`.
- `become(item, id)` swaps a piece in place. `riders()` and `seat()` keep a TV on its unit when the unit moves, turns or changes. `lights()` moves each lamp's light with it.
- `state()` and `apply(layout)` turn the room into a small JSON object and back. Everything depends on stable ids in `reg`, so do not rename original items: saved layouts would lose them.
- Call `commit()` after any finished edit. It adds an undo step and schedules the save.
- `store` saves to the artifact database: `layouts/current` is automatic, other documents in `layouts` are named copies. It never writes before the first confirmed read, and asks which to keep if someone edits before that read arrives.
- The user's own images go to the artifact's asset storage, and layouts hold only their ids. The page says so at the button.
- Capabilities are listed under "Pieces made in the page". Without them (a plain local file) the page works but says that changes are not saved.
- Tests, with a stand-in database: `node act.mjs e` (turn, swap, add, undo, reload), `f0` to `f3` (no database, refused write, late answer), `g` (catalogue sheet), `h` (all swapped), `i` (own image), `j` (phone).

- Keep item origins at floor level and centred, so swapping one piece for another is a replacement of `build`.

## Real products and fit

Code sits under `real products` and `does it fit?` in `page.html`.

- A product is a small spec: `{name, k, s, w, d, h, col, url, price}`, sizes in cm, `s` = the catalogue style it is stretched from. `define(id, spec)` adds it to `CAT`. Ids start with `p-`. Specs never change; an edit makes a new id, so saved layouts keep what they had.
- Height means the top surface for tables, desks and TV units. A bed's width is side to side, its depth head to foot.
- The list lives in the `products` collection. Each layout also carries the spec of every product it uses, so deleting a product from the list does not break a layout. New products can be added to the list with a database write, without touching the owner's layouts.
- For a product that no style resembles, add a proper `CAT` entry with its own `build`.
- `fitOf(piece)` compares parts, not whole blocks, against furniture, kitchen and walls. It gives overlaps and the gap on each side. Chairs may sit under tables. Rugs and TVs are not checked. Open doors are not modelled.
- **Accuracy:** the scale comes from the bed, so gaps can be off by a few percent. Get one tape measurement of a long wall before trusting a tight fit.
- Before each update, read `layouts` and `products` from the live database into `dollhouse/saved.json` and `saved_products.json` (id to document), then run `bash run.sh k r`. `k` checks the current layout loads unchanged, `r` every layout and piece. `l` tests the product form.

### Shop products modelled so far

- `cloudSofa()` builds modular cloud sofas in inches from a shop's dimension drawing (overall size, sofa depth, frame, seat and base heights). `cloudE` = Ebern Designs CDMB1065, `cloudL` = Latitude Run C122416617. Specs are in `dollhouse/products.json`.
- Wayfair refuses automated page loads. The pages were read in the owner's Chrome.
- Check the listed size against the drawing. CDMB1065 lists 59" deep in the table, but the drawing says 69" with the ottoman. The larger one is modelled.
- `tall` on a style is the height the shop lists when loose cushions stand above it.
- `side` marks a sofa with an ottoman or chaise on one side, which gives the "Flip side" button. Layouts store the flip as `m:1`. Swapping between two such sofas keeps the side.
- Gaps are measured in eight slices per side, so an L-shape measures from its real edge.

## Pieces made in the page, from a link or photos

Add, Products, "Add from a link or photos". Code: the "pieces built from a parts list" and "add from a link or photos" blocks in `dollhouse/page.html`.

- The page cannot open shop sites. A link is looked up by the `sample` capability with web search (`askLook`), which must match the exact product or return nothing. Marketplace listings such as Wayfair's are often not indexed, so photos or a screenshot are the dependable route.
- `askBuild` sends the images and known sizes and gets back a parts list (`parts`, `cols`), checked and clamped by `cleanParts`, drawn by `buildParts`, then scaled to the listed size. Saved as a normal product spec with `s:'parts'`.
- `est`, `web` and `pic` on a spec hold the letters (w, d, h) of sizes that were estimated, found online, or read from the images or notes. No flag means the person typed it.
- Declared capabilities: `assets`, `db`, `sample` with `images` and `webSearch`. A redeclare must list all of them.
- Tests: `act.mjs u u1 u2` with a stubbed `sample`; `rec.mjs` draws `recipes.json`. Stubs do not check what Claude really answers. The owner's first real build, a walnut dining table on 27 Dec 2026, worked and was called great. Its sizes are all estimates.
- The images are not stored, so a rebuild after a reload works from the model and the person's words only.

## Not settled yet

- No tape measurement has confirmed the scale. The living area between the TV wall and the balcony-door wall is about 320 cm in the model: ask for that one first.
- The two real paintings (`art1`, `art2`) are redrawn from the video. Straight-on photos would replace them.
- Not tried on a real phone.
- A second space has been modelled with this method. Its files are private; the reusable part is in `engine/`. Start new rooms there, not from `page.html`.
- Measuring points and modelling furniture are still done by hand, and are nearly all of the work.
