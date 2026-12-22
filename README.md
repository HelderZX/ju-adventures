# Julia's Adventures

A pixel-art endless runner. Julia runs, jumps and swims through the desert, the ocean and the forest, picking grapes and dodging pigeons and fish.

## How to play

| | Touch | Keyboard |
|---|---|---|
| Jump / swim up | Right side of the screen | Space or arrow up |
| Drop / swim down | Left side of the screen | Arrow down |
| Bubble (when the bar is full, 10 grapes) | Grape button | E |
| Pause | Button in the corner | P or Esc |
| Sound | Button in the menu and in the pause | M |

The bubble protects Julia for 8 seconds. Each grape is worth 5 points.

## Running it

| Version | Where | How |
|---|---|---|
| Web | `web/` | Open `web/index.html` in a browser |
| Android | `android/` | `cd android && ./gradlew assembleDebug` (needs the Android SDK); the APK ends up in `app/build/outputs/apk/debug/` |
| GameMaker (original) | `Ju 2.0.yyp` | Open the project in GameMaker |

The web version is a rewrite of the GameMaker game with the same drawings. The Android app shows the files in `web/`.

Add `?semente=123` to the address to always get the same course.

## How the course is made

`web/course.js` holds the rules (physics, course, collisions) and draws nothing. Each world is built in three steps:

1. The route: heights, holes, calm and hard stretches.
2. Obstacles, enemies and grapes, placed where the jump at that speed allows.
3. The ground piece of each block, chosen when both neighbours are known.

`web/game.js` draws, plays the sounds and reads touches and keys.

## Tools

| Command | What it does |
|---|---|
| `python3 tools/sprites.py` | Builds `web/sprites.png` from the GameMaker sprites and the new drawings. Run it after changing any art (needs Pillow) |
| `node tools/check.js 500 14` | Proves that 500 courses of 14 worlds can be passed, and looks for wrong pieces and floating or buried things |
| `node tools/players.js 100` | Plays 100 games as a weak, a medium and a good player |
| `node tools/same.js` | Confirms that the game in the browser gives the same result as the proof (needs Playwright) |
| `node tools/hands.js` | Uses the game with real touches and keys (needs Playwright) |
| `node tools/shots.js` | Takes pictures at any point of a course (needs Playwright) |

For the Play Store, `./gradlew bundleRelease` signs with the key described in `android/assinatura.properties` (`ficheiro`, `nome`, `senha`). Neither that file nor its key is in the repository. `android/teste.keystore` only signs test builds and must not be used for the Play Store.
