---
name: video-storyboard
description: Write the storyboard of a research video before any rendering. Use when starting a new simulation video, or when its structure or message changes.
---

# Storyboard first

A full render takes from minutes to more than an hour. A change of structure after the render costs a second
render, so the structure is fixed on paper first.

## Steps

1. Write the message of the video in one sentence. Every scene must support it, or it goes.
2. Group the scenes in 3 to 5 chapters. Each chapter has a short name (two to four words). The names appear in
   the chapter bar at the bottom of every scene.
3. Write `STORYBOARD.md` with one row per scene:

   | Scene | Chapter | Duration | What is shown | On-screen text | Numbers and their source |
   |---|---|---|---|---|---|

   - **What is shown**: the recording and the camera (recorded or new).
   - **On-screen text**: title, subtitle, labels, exactly as they will appear.
   - **Numbers**: every number on screen comes from a file (a results JSON, the recorded globals). Write the file
     next to the number. No number is typed by hand.
4. Add the opening card (title, one line of what it is) and the closing card (the message, then thanks).
5. Add a short line saying what the results come from (simulation, experiment) and what is estimated rather
   than measured. It goes in the closing card or as a note on the summary scene.
6. Count the total duration. Two to three minutes is enough for a proposal or a talk.

## Rules for the text

- One idea per line. Titles are short noun phrases; subtitles say what to look at.
- No em dashes, no colons that announce a reveal, no "not X but Y" constructions.
- Units always written (N, mm, ms). Same spelling convention everywhere (US or British, not both).
- Claims match what the simulation shows. "Simulation, real CAD" is written on every simulated scene.

Only after the storyboard is agreed: record (skill mujoco-record), then draw stills (skill video-render-review).
