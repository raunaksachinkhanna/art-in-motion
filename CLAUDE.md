# Art in Motion: context for Claude Code

A gallery of famous public-domain paintings and Indian landmarks, drawn entirely in code and set into slow, "calm crazy" motion. Owner: Raunak Khanna (@raunaksachinkhanna). It's a personal free-time project, vibe coded with Claude, and not connected to his day job.

- **Live site:** https://raunaksachinkhanna.github.io/art-in-motion/ (GitHub Pages, branch `main`, folder `/`). Pushing to `main` deploys in about a minute.
- **Deep links:** `#starry-night`, `#great-wave`, `#water-lilies`, `#taj-mahal`, `#india-gate`
- **Profile showcase:** the profile repo `raunaksachinkhanna/raunaksachinkhanna` has an "Art in Motion" section whose GIFs live in `assets/` (`india-gate.gif`, `taj-mahal.gif`, `starry-night.gif`).

## Working with Raunak

- **Show a demo before pushing.** Render screenshots or send the HTML first, and push only after he says "push". Never push unasked.
- **No em dashes** in anything he'll publish or read: posts, README text, captions, UI copy.
- He likes the restrained, hypnotic feel. Motion should be slow and layered, never frantic. Real-time motion stays real-time, and only day/night cycles get sped up for recordings.
- He cares about legality. New subjects must be public domain or freely depictable (see Legal below), and paintings are credited as "after [artist], [year]".
- He'll ask for social copy (LinkedIn, X). Keep it human and personal, not hype. He prefers not to name his employer in these posts.

## Hard rules for the code

1. **One self-contained `index.html`.** No images, no fonts to download, no libraries, no build step. Everything is drawn on one `<canvas>` with plain JavaScript.
2. **Deterministic.** Use the seeded `rand` (mulberry32, re-seeded in each piece's `init()`, for example `mulberry32(1931)`) and `noise()`, never `Math.random()` for layout, so a scene looks the same on every load.
3. **Works on phones and desktops.** Every piece scales from `S = Math.min(W, H)` (with `sc = clamp(S / 750, 0.5, 1.6)` for stroke and size scaling) and has a portrait branch when `W < H`. Test at 390x844 (phone, DPR 2) and 1440x900 (desktop).
4. **Must run at about 60fps** on a laptop. Prefer prerendering static parts into offscreen layers once in `init()`.

## How `index.html` is organized (about 1500 lines)

| Lines (approx) | What |
|---|---|
| top | CSS for the overlay UI (title, artist line, dots, hint, fade) |
| ~61-128 | Helpers: `mulberry32`, `R(a,b)`, `pick`, `clamp`, Perlin `noise(x,y,z)` (about -1..1), `lerp`, `layer()` (offscreen canvas at DPR), cubic bezier `bz`/`bzd` |
| ~130 | `starry`: Starry Night (after Van Gogh, 1889) |
| ~376 | `wave`: The Great Wave (after Hokusai, c. 1831) |
| ~649 | `lilies`: Water Lilies (after Monet, 1906) |
| ~795 | `hex2rgb`, `mixc`, `css` color helpers, `TAJ_KF` keyframes, `taj`: Taj Mahal (original) |
| ~1102 | `IG_KF` keyframes, `indiaGate`: India Gate (original) |
| ~1426 | Gallery controls: `pieces` array, `resize`, `start`, `go`, input, `loop` |

### The piece interface

```js
const myPiece = {
  id: 'my-piece',                 // used for the URL hash
  name: 'Title', artist: 'after X · 1888', // or 'a subtitle · original'
  dark: false,                    // true = dark UI text (for light backgrounds, like the Great Wave paper)
  init() { /* reseed rand, size things from W/H, prerender layers */ },
  frame(t, dt) { /* draw everything into global ctx; t and dt in seconds */ }
};
```
Register it by adding it to `const pieces = [...]`. `init()` runs again on every resize. The main `ctx` already has the DPR transform, so draw in CSS pixels. Reset any `globalAlpha` or `globalCompositeOperation` you change.

### Techniques already used (reuse them)

- **Trail canvas (Starry Night):** particles stroke into an offscreen layer that fades about 3% per frame. Glows are drawn on the main ctx after `drawImage`, never into the trail, or they saturate.
- **Flow field:** the sum of gaussian vortices plus Perlin noise angle gives the swirling sky.
- **Path2D shapes plus clip for detail (Great Wave):** the wave outline is a bezier `Path2D`. The ribs are the same curve stroked repeatedly with translation inside `clip(path)`. Foam claws sit along the lip using the bezier normal.
- **Low-res buffer for painterly softness (Water Lilies):** brush dabs render into a canvas at 0.34 scale, then get scaled up with smoothing.
- **Day/night tint pipeline (Taj, India Gate):** static artwork is painted once in neutral "white light" colors into `land`/`bld`. Each frame it's copied to a tint layer, `multiply` filled with the light color (or a vertical gradient), then `destination-in` masked with the original. Keyframe arrays (`TAJ_KF`, `IG_KF`) hold phase, sky colors, light color and star or floodlight amounts, interpolated with smoothstep. Phase is `p = (t / this.CYCLE + offset) % 1`. The cycles are 96s for the Taj and 90s for India Gate.
- **Water reflection (Taj):** the upper scene goes into a `scene` layer, then gets mirrored into the pool clip with 2px strips that each have a sine x-offset ripple.

### Piece notes and decisions

- **Starry Night:** stars and moon are vortices too. The cypress is a noise-wobbled silhouette with flame strokes, plus a village with flickering windows.
- **Great Wave:** paper texture, Fuji, a breathing big wave plus a small wave, spray particles, two boats. On portrait the stage is 1.35x the width and crops the sides.
- **Water Lilies:** pads, flowers, ripples and a wandering sun reflection.
- **Taj Mahal:** the frontal view down the reflecting pool with cypress rows. Dawn pink, white noon, gold sunset and moonlit blue, with birds, fountains, mist and stars. Its proportions are tuned so the minarets fit on phones (`hw = min(W*0.36, ...)`).
- **India Gate:** frontal view, golden hour to night. It has paper kites and black kites (birds), lamp posts that flicker on at dusk, traffic (car bodies by day, light trails by night), people with balloons, the canopy visible through the arch, and a tricolor floodlight moment around phase 0.6. Only "INDIA" is inscribed. **Raunak asked to remove the MCMXIV and MCMXIX year inscriptions, so don't add them back.** The tree line is deliberately low and bumpy because Delhi is flat.

## Testing and capture

`tools/capture.py` swaps the page clock for a virtual one, so captures are frame-exact on any machine. It needs `pip install playwright`, `playwright install chromium` (or set `CHROME=/path/to/chrome`) and `ffmpeg`.

```bash
# Screenshot a moment (phase 0..1 of the day cycle for Taj and India Gate)
python tools/capture.py shot india-gate --phase 0.6 --size 1440x900
python tools/capture.py shot taj-mahal  --phase 0.95 --size 390x844

# LinkedIn video (4:5, golden hour to tricolor, with end card). This exact command made the posted clip.
python tools/capture.py video india-gate --cycle 40 --seconds 28 --size 1080x1350 --endcard

# Profile README GIFs (rendered at 600x750, scaled to 320 wide)
python tools/capture.py gif india-gate   --cycle 12 --seconds 8
python tools/capture.py gif taj-mahal    --cycle 10 --seconds 8
python tools/capture.py gif starry-night --seconds 6 --warmup 2 --fps 12 --gif-colors 96
```
Before showing anything, check the browser console for errors and look at screenshots at both phone and desktop sizes, at several phases.

## Legal (why the subjects are safe)

- **Paintings:** Van Gogh (died 1890), Hokusai (died 1849) and Monet (died 1926) are all public domain. No museum photos are used, and everything is redrawn in code.
- **Taj Mahal:** built 1631-1653, freely depictable.
- **India Gate:** designed by Sir Edwin Lutyens (died 1944). The copyright has expired, and India also allows depicting buildings in public places.
- **Burj Khalifa (on hold, by Raunak's choice):** the design is modern and Emaar's asset policy prohibits using its visuals in advertising or branding. Don't build it unless he asks again, and keep it off anything sold.
- Third-party code: only Ken Perlin's improved-noise algorithm (standard reference port) and the mulberry32 PRNG snippet, both widely reused. Everything else is original. The code is under the MIT license.

## Ideas he has floated or liked

- **Next up: Golden Temple (Sri Harmandir Sahib, Amritsar).** Full build brief in `specs/golden-temple.md`. Amritsar is Raunak's city, so treat it with extra care.
- Later India ideas: Varanasi ghats at Ganga aarti, Hawa Mahal with kites for Makar Sankranti (mid-January), Gateway of India in the monsoon, a Raja Ravi Varma or Amrita Sher-Gil painting. Avoid modern buildings still under copyright (Lotus Temple, Statue of Unity).
- Klimt's *The Kiss* (shimmering gold mosaic), Turner's stormy seas, Hokusai's *Red Fuji* through dawn colors, Munch's *The Scream*.
- More Indian landmarks.
- Repost India Gate around **Republic Day (26 January)**, maybe with a new tricolor-focused clip.

## Repo layout

```
index.html      the whole gallery
README.md       public description (update it when adding a piece)
LICENSE         MIT, (c) Raunak Khanna
.nojekyll       serve files as-is on Pages
tools/capture.py screenshots, videos and GIFs
specs/          build briefs for upcoming pieces
CLAUDE.md       this file
```
Commit as Raunak Khanna <raunaksachinkhanna@gmail.com>.
