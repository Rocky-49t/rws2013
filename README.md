# Ririqia War Simulator 2013

A campaign shooter that runs in the browser. May 2013: Ririqia invades three countries before breakfast, and announces that it has already won. You play both sides of what happens next.

**Status: Round 3 of 3 is finished.** Both campaigns can be played from start to finish: twelve missions each, five interludes, ten side operations and an epilogue. There are also single battles against the computer, and forty-eight posters and letters to find. The full plan is in [docs/PLAN.md](docs/PLAN.md).

**The Coalition: *Somebody Else's Desert***

| Mission | You are | What it is |
|---|---|---|
| Wrong Airport | Marsh | Ninety paratroopers land at an airport that changed hands an hour ago |
| Home Address | Faisal | One night to get three families out of Riyadh |
| Tuwaiq | Kowalczyk | A tank battle over thirty-six square kilometers, and a cliff that is held by an armored division |
| Detroit, 4:12 p.m. | Ray Kowalczyk | Three quiet minutes |
| The Longest Second | Marsh | The offensive is winning, and then the front is struck |
| Last Flight Out | Marsh and Faisal | The fall of Riyadh |
| Quiet Water | Wren | A swim into the harbor of Jeddah, and a faster way out |
| Scud Weather | Wren | A small helicopter, a large desert, and launchers that may be actors |
| Return Address | Marsh and Faisal | Riyadh again, with equipment that shouldn't exist yet |
| The Crossing | Kowalczyk | A bridge over the Suez Canal, built under fire |
| Department Q | Wren | A convoy in the mountains that nobody admits to |
| The Ring Road | Kowalczyk and Marsh | The assault on Raqhrad |
| Nobody Home | Faisal and Wren | The palace, room by room |
| False Lead No. 412 | An investigator | Nine years later |

Side operations: Coo Tar Air, Hog Season, Dead Letters, Return to Sender and The Mint.

**Ririqia: *Glorious***

| Mission | You are | What it is |
|---|---|---|
| The Parade | Private Qirro | A victory parade that is told to keep going south |
| Ten Thousand Tanks | Major Zarqa | Ten of them move. A night drive through burning oil wells, and a man with a suitcase |
| Form 1: Victory | Raqi, a clerk | A battle report, with the bad words taken out |
| Advancing Backwards | Sergeant Qirro | A retreat that may not be called one, with a truck, six mines and a blue kettle |
| Inventory | Captain Ruqan | One medal for every missile crew, and a bombing that goes by the numbers |
| Pearl of the Desert | Major Zarqa and Lieutenant Qirro | The storming of Riyadh, with four real tanks and twelve inflatable ones |
| Form 67,000 | Raqi | A letter for which there is no form |
| The Wrong Side of the Canal | Captain Ruqan | Twenty-seven guards cross the Suez Canal at night, and four divisions are sure to follow |
| Goat Pass | Captain Qirro | A minefield, a map that the Supreme Leader drew when he was six, and a goat |
| Form 12-B: Minor Inconvenience | Raqi | Three tubes, one photograph and several people who were never there |
| Night of the Lanterns | Major Zarqa | Nine tanks in a dust storm, and lights that can see heat |
| Everybody Else | Colonel Qirro | One town, one bakery, four armies, and a truce that ends at six |
| One Tank | Major Zarqa | Four thousand people on one road, and one tank behind them |
| Counteroffensive | General Qirro | An attack by eleven divisions, with thirty people and a bus |
| Field Marshal | Field Marshal Qirro and Captain Ruqan | A baton, a palace, nine people and a door |
| Form 1: Corrected | Raqi | The same form as in May, with the real numbers |

Side operations: Morale Officer, Spare Parts, The Navy, Electricity Bill and Statue Duty.

**Skirmish.** Single battles on five maps, on either side, with bots for everybody else: *Sectors*, *Armored clash* and *Hold*.

**Posters and letters.** Every mission hides two: the Ministry's posters, with what the lady who draws them wrote on the back, and mail that nobody has picked up. They're kept in a gallery.

## Playing

Use a desktop version of Chrome, Edge or Firefox with a mouse and keyboard. The game measures your graphics chip on first launch and picks a quality level. *Graphics test* on the title screen runs a longer benchmark and gives you a result to copy.

| Keys | |
|---|---|
| W A S D, Shift, Space, C, Z, Q/E | Move, sprint, jump, crouch or slide, lie down, lean |
| Mouse, R, B, 1–4, G, V | Aim and fire, reload, fire mode, weapons, grenade, melee |
| F | Use, get in, get out |
| T | Order the squad to a spot or a target. Hold for the wheel |
| X | Support calls |
| H, M, Y | Dress a wound or repair, map, vehicle camera |
| ` | Cheat console. Type `help` |

Everything can be rebound in Settings.

## Running it yourself

Needs Node 22 or newer.

```bash
npm install
```

```bash
npm run dev
```

`npm run build` writes the finished site to `dist/`. Pushing to `main` publishes it to GitHub Pages, once the repository's *Settings > Pages > Source* is set to *GitHub Actions*.

Useful addresses while developing: `/?m=c1&stage=2&auto` starts a mission at a stage without clicks.

## Tests

```bash
npm test
```

```bash
npx tsx tests/walk.ts c1 0 god
```

The first runs the quick checks. The second lets a bot play a whole mission.

## Rebuilding assets

The finished assets are in `public/assets`, so none of this is needed to play or change missions.

| What | How |
|---|---|
| Models | `tools/models/build.py`, with a Python that has Blender's `bpy` |
| Maps | `npx tsx tools/maps/bake.ts <map>`, needed after moving anything on a map |
| Textures, skies, terrain, signs | `tools/textures`, `tools/sky`, `tools/terrain`, `tools/signs` |
| Sound and music | `tools/audio` |
| Voices | `npx tsx tools/voice/build.ts <folder with the speech model>`, needed after changing dialogue |
| Menu pictures | `node dev/art.mjs <name> save` while the development server runs |

## Credits

Surfaces and skies from [Poly Haven](https://polyhaven.com) (CC0). Real-world flags from [flag-icons](https://github.com/lipis/flag-icons) (MIT). Voices made with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0). Rendering on [Three.js](https://threejs.org) (MIT), pathfinding with [Recast Navigation](https://github.com/isaac-mason/recast-navigation-js) (MIT). Fonts under the SIL Open Font License.

Elevation data from the [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) dataset, including SRTM and GMTED2010 by NASA and the USGS.

This is a work of fiction and satire. Ririqia does not exist, and the people named in it are caricatures.
