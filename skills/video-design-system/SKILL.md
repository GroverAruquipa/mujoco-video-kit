---
name: video-design-system
description: Visual rules for research videos made with kit/ui.py (layout grid, typography, one accent color, chapter bar, live plots, numbers, callouts, text style). Use when writing or changing any scene.
---

# Design system

All graphics are drawn with PIL on a 1920 x 1080 RGBA layer (`kit/ui.py`). The look comes from restraint:
one typeface, one accent color, grays for everything else, generous margins.

## Layout

- Margins of 72 px on every side. Header at y = 64, chapter bar at y = H − 46.
- Title at (72, 150), 64 px SemiBold; subtitle 30 px Regular in gray under it.
- The robot plate fills the left two thirds; the data column starts at x ≈ 1180 on the right.
- Nothing overlaps: title, robot, plot, numbers and bar each have their own zone. Check it on stills.

## Typography and color

- Inter (Display for titles and big numbers, Text for labels). Sizes: 64 title, 30 subtitle, 58 numbers,
  22 to 24 labels, 17 to 20 legends and axis values.
- Ink (24, 25, 30) for text, three grays for secondary text and lines, one blue accent (31, 91, 219).
- The accent marks the quantity the video is about (the estimate). The reference is gray and thicker, drawn
  under it, so agreement reads as the blue line lying on the gray one.

## Elements

- `header`: chapter number and name top left, a note top right ("simulation, real CAD").
- `chapter_bar`: one segment per chapter; the current one fills while the scene plays.
- `plot`: drawn up to the current time with a dot at the end; a few grid lines with values on the right.
- `number`: big value with a small label under it. Values come from data, formatted with fixed decimals.
- `callout`: dot on the part, short straight line (under about 150 px), label in 24 px. Labels sit beside the
  robot, never on top of it, and lines never cross each other or the robot.
- `title`, `text`: enter by rising 18 px and fading in, staggered by 0.15 to 0.4 s.
- Scenes fade from and to the background in 0.45 s. Header and bar fade only at the first and last scene of
  each chapter, so they stay still across cuts inside a chapter.

## Text style

- English on screen. One idea per line. No em dashes, no reveal colons, no "not X but Y".
- Every simulated scene says so. The closing card says what is estimated rather than measured.
- Same spelling convention everywhere.
