# Build brief: Golden Temple (Sri Harmandir Sahib, Amritsar)

Piece #6 for Art in Motion. Read `CLAUDE.md` first for the code conventions, the piece interface and the capture tool. This piece matters personally to Raunak: Amritsar is his city. It should feel reverent, peaceful and luminous, the calmest piece in the gallery, while still constantly alive.

**Do not push until Raunak has seen screenshots and says "push".**

## Identity

```js
id: 'golden-temple',
name: 'Golden Temple',
artist: 'Sri Harmandir Sahib, Amritsar · original',
```
Add it to the end of `pieces`. Seed with `mulberry32(1604)` (the year the Harmandir Sahib was completed).

## The scene

A view across the **Amrit Sarovar** (the sacred pool) from the parikrama (the marble walkway around it), looking at the temple standing in the water.

```
 sky (time-of-day gradient, stars at night)
 ──────────────────────────────────────────────  far skyline: white parikrama buildings with arches, 1-2 distant towers
        [Nishan Sahib flags]      ✦ dome ✦
                               ┌──────────┐
  Darshani Deori ═══causeway═══│  temple  │       temple sits on a low platform in the water
  (gateway, left)  lamps ↑↑↑   └──────────┘
 ~~~~~~~~~~~~~ Amrit Sarovar: full reflection with ripples and gold glints ~~~~~~~~~~~~~~
 ────────── near parikrama edge (white marble, a few walking silhouettes) ──────────
```

- **Temple:** centered horizontally (slightly right on landscape so the causeway can stretch left). Its base sits on the water line at about 0.52H on landscape and 0.48H on portrait.
- **Causeway (Guru's Bridge):** a straight raised white-marble walkway from the temple's left side to the gateway, with a row of ornate golden lamp posts carrying lanterns. On portrait it can run off the left edge.
- **Darshani Deori:** the gateway building at the far end of the causeway. Keep it simpler and smaller than the temple: white and gold with a few small domes.
- **Far parikrama buildings:** a low continuous band of white buildings with arched openings across the far side of the pool, plus one or two tall slender towers in the distance. Pre-render them into the static layer.
- **Nishan Sahib:** one or two tall flagpoles behind and to the left, each with a saffron triangular flag that waves (a sine-deformed polygon). A simple Khanda emblem on the flag is fine at small size. Keep it accurate or leave it off rather than inventing a symbol.
- **Near edge:** a band of the white marble parikrama at the bottom, about 8-10% of the height, with a subtle inlay pattern.

## The temple itself (build it from simple shapes, like the Taj)

Use a unit `u` from the temple width (`u = templeWidth`). Define every coordinate as `X(x) = cx + x*u` and `Y(y) = base - y*u`, like `taj.paintLand`.

- **Platform:** a low marble base in the water, x -0.62..0.62, y 0..0.05.
- **Lower storey:** white marble, x -0.5..0.5, y 0.05..0.40. Use cusped arches (Sikh and Mughal scalloped arches, not plain pointed ones). Draw a central doorway plus two arches on each side, with a gold frame around the doorway. Add a thin gold band at the top.
- **Upper storey, the golden part:** gilded copper, x -0.46..0.46, y 0.40..0.70. Give it a row of small arched windows with gold-on-gold relief: darker gold recesses and bright gold frames. Add a projecting cornice (chhajja) line at about 0.70.
- **Parapet and corner kiosks:** a gold parapet band, plus four small domed chhatris on the corners. In the frontal view you see two at x ±0.42 and two smaller, slightly higher ones behind at x ±0.30.
- **Main dome:** the famous inverted-lotus dome. Start with a fluted base of lotus petals at y 0.74. The body is a bulbous, ribbed gold dome reaching its widest point (about ±0.24) around y 0.86 and closing to the top at about y 1.02. Draw 8-10 vertical ribs as curved strokes in a darker gold. Add a thin bright rim highlight on the lit side.
- **Finial:** a stacked kalash (pot shapes) with a small umbrella (chhatra) on top, reaching about y 1.15.

### Gold rendering (the most important part)

Gold shouldn't be a flat yellow. Use a horizontal gradient across each gold shape: `#8a6516` in shadow, `#c9962e` mid, `#f3c650` lit, `#fff0b0` highlight. Then add **moving specular glints**: a few small bright soft spots that slide slowly across the dome and upper storey. Use a radial gradient with a `screen` composite, clipped to the gold path. Their position follows the sun (day) or the floodlights (night). These glints make it feel alive.

## Time of day (cycle about 100s, start just before sunrise)

Reuse the `TAJ_KF` and `IG_KF` keyframe approach and the multiply tint pipeline for the marble and buildings. Draw the gold separately with its own glow so it never goes muddy.

| Phase | Mood | Notes |
|---|---|---|
| 0.00 | **Amrit vela (pre-dawn)** | Deep blue sky with stars fading. The temple is floodlit warm gold, and the reflection is the brightest thing on screen. Lamps are on. |
| 0.12 | **Sunrise** | Pink and peach sky, gold starting to blaze. Mist over the water. |
| 0.30 | **Morning** | Soft blue sky, white marble crisp, gold bright with sun glints. |
| 0.50 | **Midday** | Strongest gold, sharpest glints on the water. |
| 0.66 | **Golden hour** | Everything amber, long warm light, gold almost orange. |
| 0.76 | **Dusk** | Purple sky. The causeway lamps and building lights flicker on one by one, like the India Gate lamp posts. |
| 0.86-1.0 | **Night** | Navy sky with stars. The temple floodlit gold glows into the sky (halo) and onto the water. Very still. |

## Water: the Amrit Sarovar

- **Reflection:** reuse the Taj method. Render the upper scene to a `scene` layer, then mirror it into the pool with 2px strips that each get a sine x-offset. Ripples should be **gentler** than the Taj, and grow slightly toward the viewer.
- **Water tint:** the sarovar reads green-teal (`#3f6f6a` to `#2a4d50`) mixed with the sky color. Overlay this tint at about 35% so the reflection stays clear.
- **Gold glints on the water:** a column of short horizontal bright dashes under the temple that flicker with `noise()`. They should be strongest at midday and golden hour, and warm and softer at night.
- **Occasional slow ripples:** expanding ellipse rings, like Water Lilies, but rare and subtle.
- **Optional:** the dark shapes of the large fish in the sarovar gliding just under the surface, very faint and rare.

## Life in the scene (keep it calm)

- **Pigeons:** a small flock that lifts off, circles the dome, and settles on the parapet again on a slow cycle. This should be the most visible motion.
- **Devotees:** tiny silhouettes walking along the near parikrama and the causeway, **always clockwise around the pool**, which means right to left on the near edge and toward the temple on the causeway. Head coverings in their silhouettes (turban and dupatta shapes), with variety in height and pace. Keep them dark, simple and respectful, and never caricatured.
- **Lamps:** the lanterns on the causeway lamp posts glow at dusk and night with a soft radial glow, mirrored in the water.
- **Flags:** the Nishan Sahib flags wave slowly in the breeze.
- **Mist at dawn:** low soft bands over the water, like the Taj mist.
- **Stars at night:** twinkling, fading out before sunrise.

## Respect rules (non-negotiable)

- No text from scripture, and no made-up Gurmukhi lettering on the building. Use abstract ornament.
- Don't put anything inside the inner sanctum, and add no gimmicks: no fireworks, no tricolor lighting, no floating objects that don't exist there.
- People are calm silhouettes only, with no faces and nobody in the water.
- If you're unsure whether something is accurate, leave it out.

## Performance and layout

- Pre-render the static layers in `init()`: far buildings, the temple in neutral light, the gateway, the causeway and the near parikrama. Animate only the tint, gold glints, lamps, flags, birds, people, water and reflection.
- Portrait (`W < H`): the temple is slightly larger relative to width, the causeway runs off the left edge, and the pool takes the bottom 40%.
- Stay at about 60fps. The reflection strip loop is the most expensive part, so keep strips at 2px.

## Before showing Raunak

1. Run `python tools/capture.py shot golden-temple --phase P --size 1440x900` and `--size 390x844` for P = 0.02, 0.15, 0.5, 0.68, 0.8 and 0.92. Look at every image yourself first.
2. Check the console for errors, and check the frame rate.
3. Send him the screenshots, or the HTML itself, to view. **Wait for "push".**
4. After approval, add the piece to `README.md` (bullets and deep links) and to `CLAUDE.md` (piece notes), then commit as Raunak Khanna and push.

## Facts (for any captions or the README)

- Sri Harmandir Sahib is the holiest gurdwara of Sikhism. Guru Arjan Dev completed it in 1604, and the upper floors were covered in gilded copper in the early 1800s under Maharaja Ranjit Singh.
- Pilgrims walk the parikrama clockwise. The temple has four entrances, as an open welcome to everyone.
- Verify any additional fact with a source before writing it into public text. No em dashes in any copy.
