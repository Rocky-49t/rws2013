# Ririqia War Simulator 2013

A campaign shooter that runs in the browser. May 2013: Ririqia invades three countries before breakfast, and announces that it has already won. You play both sides of what happens next.

**Status: Round 1 of 3.** The engine and three missions are finished. The full plan is in [docs/PLAN.md](docs/PLAN.md).

| Mission | Side | What it is |
|---|---|---|
| Wrong Airport | Coalition | Ninety paratroopers land at an airport that changed hands an hour ago |
| Tuwaiq | Coalition | A tank battle over thirty-six square kilometers, and a cliff that is held by an armored division |
| The Parade | Ririqia | A victory parade that is told to keep going south |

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
