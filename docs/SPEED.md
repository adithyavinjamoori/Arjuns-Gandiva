# Speed milestone: before and after

29 December 2026, branch `gandiva-new-story`, against commit `113ab22`. Laptop: Intel Iris Xe, on battery, "Balanced" power mode.

**A correction to AUDIT.md:** its times were taken while the game's title screen was also running in another tab and using about 80 % of the graphics chip, so they are slower than real play. The times below were taken with that screen paused, old and new version in turns, the chip warm.

## Result at 1280 x 720 (ms for one picture, less is better)

| Scene | Before, starting quality | Now, starting quality | Before, low | Now, low |
|---|---|---|---|---|
| Forest road fight | 73.6 to 97.2 | 41.0 to 42.6 | 34.0 | 28.1 |
| Ashram | 66.2 to 76.5 | 32.7 to 33.4 | 29.7 | 24.9 |
| Raid | 63.3 to 66.4 | 33.8 to 35.6 | 30.1 | 25.1 |
| Fort | 42.9 to 48.0 | 25.8 to 27.7 | 21.0 | 17.6 |

The starting quality is now drawn at 1280 x 720 instead of 1600 x 900, so part of that gain is fewer pixels. "Low" is the same number of pixels in both.
These times make the processor and the graphics chip wait for each other; real play is a little faster.

**Live play, forest road fight, Auto:** starts at 24 to 30 FPS, goes down one small step after about 7 seconds (drawn at 1088 x 612), then holds 32 to 37 FPS.

## What changed

| Change | Effect |
|---|---|
| Starting quality fits the graphics chip; built-in chips aim for 30 FPS and never draw larger than the window | Largest gain |
| Quality moves in 11 small steps | No sudden loss of shadows |
| Leaves use a simpler light model; ground, buildings and finishing do less hidden work | Low quality about 17 % faster, together with the lines below |
| Shadows look at 5 points, and at 12 more only at their edges | |
| People far away use a third to half of the triangles; people behind the camera are left out | 946k to 776k triangles in the forest fight |
| Near things are drawn first, the ground last | About 5 % |
| Materials are no longer set up again in every picture | Processor time for drawing about halved |
| Every effect is made ready while loading | Slowest frame when first shooting: 1.3 s to 0.07 s |
| Title screen draws at half the rate | Less heat and battery |
| Files that fail to arrive are asked for again | No more hanging on "Gathering arrows" |

New in the pause menu: **Picture** (Auto, Low, Medium, High) and **Show speed**.

## Checked in the running game

Owl eye shot (25 points), arrows on enemies, Medium boar fight, running, rolling, riding, climbing, the four picture settings, the fort, raid, boar and fish scenes, the phone layout in a desktop browser.

Not checked: a real phone, full play from beginning to end, installing as an app and playing offline, other graphics chips. At 1920 x 1080 only a halfway version was timed (74 ms against 119 ms in the forest fight).
