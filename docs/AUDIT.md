# Gandiva: technical audit (Prompt 1)

29 December 2026, branch `gandiva-new-story`, code at commit `113ab22`. No game file was changed.
**Measured** means the game was run and timed. **Read** means it comes from reading the code only.

## 1. In short

- The game is complete and playable: six chapters, twelve main tasks, three difficulty levels, offline support.
- **Speed is the biggest problem.** Your laptop has an Intel Iris Xe, a graphics chip built into the processor. At 1280 x 720 the starting quality gives about 13 to 16 pictures a second in the busy scenes. The target in your plan is 30.
- Characters, combat and cinematics can all be improved on the present code. No rebuild and no new engine is needed.

## 2. Measured baseline

Intel Iris Xe, Core i5-1135G7, 15.7 GB memory, Windows display scale 125 %. Middle value of 20 frames, game rules included, noon light.
FPS is worked out as 1000 / ms. It was timed in a background tab, so play in front may differ a little.

| Scene | Window | Quality | Drawn at | ms | FPS | Draw calls | Triangles |
|---|---|---|---|---|---|---|---|
| Forest road fight | 1280 x 720 | 3 (start) | 1600 x 900 | 75.9 | 13 | 147 | 946k |
| Forest road fight | 1280 x 720 | 2 | 1408 x 792 | 51.3 | 19 | 144 | 946k |
| Forest road fight | 1280 x 720 | 1 | 1088 x 612 | 36.0 | 28 | 144 | 946k |
| Ashram | 1280 x 720 | 3 (start) | 1600 x 900 | 66.8 | 15 | 109 | 1011k |
| Ashram | 1280 x 720 | 1 | 1088 x 612 | 30.5 | 33 | 108 | 1011k |
| Raid (most enemies) | 1280 x 720 | 3 (start) | 1600 x 900 | 61.6 | 16 | 148 | 1123k |
| Raid (most enemies) | 1280 x 720 | 1 | 1088 x 612 | 31.0 | 32 | 147 | 1123k |
| Fort | 1280 x 720 | 3 (start) | 1600 x 900 | 43.4 | 23 | 67 | 617k |
| Forest road fight | 1920 x 1080 | 3 (start) | 2400 x 1350 | 118.5 | 8 | 145 | 946k |
| Forest road fight | 1920 x 1080 | 1 | 1632 x 918 | 48.8 | 20 | 144 | 946k |

The game lowers its own quality when frames are late, so play starts slow and then settles.

**What costs the time** (forest road fight, 1280 x 720; each part switched off in turn)

| Switched off | Quality 3: 71.8 ms | Quality 1: 32.0 ms |
|---|---|---|
| All plants | 43.7 | 25.4 |
| Trees only | 54.6 | 25.9 |
| Grass blades only | 69.3 | 29.7 |
| Shadow map not redrawn | 65.8 | 29.1 |
| Lowest quality (0), nothing removed | n/a | 30.0 |

- At high quality the number of pixels is the limit, and trees are the largest single part.
- At low quality fewer pixels no longer help (30.0 against 32.0 ms). Then the limit is triangles and processor work.
- The game rules take 1.5 to 6.7 ms of each frame.

**The new trees and grass, old against new, same test**

| Scene | Quality 3 old | Quality 3 new | Quality 1 old | Quality 1 new |
|---|---|---|---|---|
| Forest road fight | 62.3 | 76.8 | 33.7 | 33.9 |
| Ashram | 53.2 | 67.7 | 30.7 | 28.8 |
| Raid | 55.8 | 61.2 | 30.1 | 29.1 |

An earlier test in a small window showed only about 3 ms more. At a normal window size and high quality it is 5 to 15 ms more.

**Loading and memory:** 50 files, 27.4 MB unpacked. `men.json` alone is 20.5 MB (8.5 MB when sent by GitHub Pages). About 103 MB of script memory, 218 shapes, 71 pictures, 79 shader programs.

**Not measured:** real phones, installing as an app, playing offline, frame rate in a tab in front, other graphics chips.

## 3. Existing architecture (read)

| Part | File | What it does |
|---|---|---|
| Game rules, input, camera, story flow, screen | `js/main.js` | 400 very dense lines, 142 KB: more than a third of the code |
| Land, sky, sun, walls, plant placing | `js/world.js`, `js/green.js` | One height function shared by picture and rules |
| Buildings and story places | `js/places.js`, `assets/solid.json` | Shapes built in code |
| People | `js/people.js`, `js/men.js` | 18 characters, own skeleton, recorded walk, jog and run |
| Horse and animals | `js/horse.js`, `js/beasts.js`, `js/herds.js` | |
| Picture finishing | `js/film.js` | Glow, contact shadows, sun rays, colour |
| Effects, sound, story | `js/fx.js`, `js/audio.js`, `js/story.js` | All sound is made in the browser |
| Offline | `sw.js`, `manifest.webmanifest` | Files come from the stored copy first |

There is no build step. The only library is three.js r180.

## 4. Strengths to keep

- Movement: walking, running, rolling, climbing, swimming and riding already share one controller.
- Recorded human motion for walking and running, with blending between poses.
- Plants, rocks and effects are drawn in groups, so draw calls stay low (63 to 148).
- Enemies already see, remember, search, call friends, take turns to attack, raise shields and stagger.
- Quality already adapts to the machine. Saved games carry a version number.

## 5. Weaknesses

**Visual**
- Arjuna wears white and orange. Your plan asks for deep blue, saffron, bronze and gold.
- Standing still, jumping and sword blows are made in code, not recorded, and look stiffer than walking.
- Buildings use one plain stone material. Panchala, Virata and the fort look too alike.
- Weather, floating dust or leaves, and waterfalls are missing. Time of day changes only in steps.

**Gameplay**
- Enemy behaviour is one long function with many flags. New enemy types are hard to add safely.
- Enemies never retreat and do not patrol. Only the boar has clear phases.
- The fort chief is a larger asura with more health, not a real boss.
- On Easy and Hard the boar still breaks off many charges early. On Medium this is fixed.

**Storytelling**
- The `cut` steps only fade and move the player. There are no camera scenes, chapter openings or boss entrances.

## 6. Performance bottlenecks, in order

1. The picture is drawn larger than the window: 1.25 times each way at the starting quality on your screen.
2. Tree leaves: many see-through layers over each other.
3. Characters have no simpler version for distance. Arjuna is about 71,000 triangles, Drona 82,000, each enemy 27,000 to 37,000.
4. Shadows of everything near are redrawn on every frame.
5. `men.json` stores its data as text, which makes it a third larger than needed.

## 7. Assets, and where GLB models help

| Need | Advice |
|---|---|
| Arjuna | Keep the present model and rework clothes and ornaments. A new GLB would need its own grip, climbing, riding and mounting poses, all of which work now |
| Idle, jump, sword, hit and fall motions | Recorded clips. The CMU library already in use allows this. Mixamo is possible, but you must sign in yourself, and its raw files may not be suitable for a public repository: check its terms first |
| Pillars, gates, shrines, carts, camp items | Good use of GLB: modular pieces, drawn in groups. Needs a small loader, stored with the game for offline play |
| Stone, sandstone, snow, bark | Poly Haven and ambientCG, CC0 |
| Sketchfab models | Only after checking each licence. Your rule is that the game may be sold |

## 8. Proposed structure

Move parts out of `main.js` one at a time, each with its own test, and only when a milestone needs it:

- `js/enemy.js`: states and enemy types (Prompt 4)
- `js/boss.js`: phases, health bar, entrance (Prompt 4)
- `js/scene.js`: camera scenes, chapter openings, skipping (Prompt 5)
- `js/stats.js`: the diagnostics panel (Prompt 6)

## 9. Top 15 improvements

| # | Improvement | Impact | Effort |
|---|---|---|---|
| 1 | Start at a quality that suits the graphics chip, and never draw larger than the window on built-in chips | High | Small |
| 2 | Simpler versions of characters for distance | High | Medium |
| 3 | Cheaper leaves: fewer layers, simpler shading far away | High | Medium |
| 4 | Diagnostics panel: FPS, frame time, draw calls, triangles | Medium | Small |
| 5 | Arjuna's clothes and ornaments in blue, saffron, bronze and gold | High | Medium |
| 6 | Arjuna's new face (four are ready to choose from) | High | Small |
| 7 | Camera scenes with chapter openings, always skippable | High | Medium |
| 8 | Enemy states in their own file, bandit first | High | Medium |
| 9 | Bandit commander as a real boss | High | Medium |
| 10 | Recorded idle, jump and sword motions | Medium | Medium |
| 11 | Redraw shadows less often | Medium | Small |
| 12 | `men.json` as plain binary: about 5 MB smaller unpacked | Medium | Small |
| 13 | Gurukul and forest building kit | High | Large |
| 14 | Elite warrior and asura phases | Medium | Large |
| 15 | Smooth day and night, dust, leaves, weather | Medium | Medium |

## 10. What must not break

Keyboard, mouse and touch control · shooting, headshots, slow motion · the owl and fish eye shots · walls and climbing · riding and mounting · rolling · saved games (version 3) · dharma, tejas, health and points · difficulty levels · checkpoint screen · task picker · offline play · GitHub Pages.

## 11. First three steps

1. **Speed first** (numbers 1, 2, 3, 4 and 11). Your plan puts this last. I advise doing this part first, because every later improvement adds work for the same chip. Goal: 30 FPS at 1280 x 720 in the forest road fight.
2. **Arjuna** (numbers 5, 6 and 10): the face you choose, new clothes and colours, recorded idle.
3. **The Gurukul and forest slice** (numbers 7, 8, 9 and 13): one short level polished from beginning to end, with an opening scene and the bandit commander.
