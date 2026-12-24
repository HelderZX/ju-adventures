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

The game is one GameMaker project (`Ju 2.0.yyp`, GameMaker 2024.14). Every version comes out of it.

| Version | How to build | Where it ends up |
|---|---|---|
| Windows | `powershell -File tools\compilar.ps1` | `build\windows` |
| Browser | `powershell -File tools\compilar.ps1 browser`, then `python tools/pagina.py` | `web/`, which is what https://ju-adventures.helderzx.com serves (published on every push to `main` that changes it) |
| Android | From GameMaker, once the Android paths and the signing key are set in its preferences | |

The project is one object and the scripts in `scripts/`. `extensions/ext_browser` is the only code outside GML: a few lines of JavaScript, used in the browser only, for what GameMaker cannot ask the browser (pixel density, touches in the order they happen, leaving the page). The game has no vibration and ignores the phone's camera cutout.

`referencia/` is the JavaScript version the GameMaker project was ported from. It is no longer published: it stays as the source of the art sheet and as the reference the tests compare the GameMaker game against, because the proof that every course can be passed runs on its rules. `android/` is the old app that wrapped it, kept until GameMaker builds the Android package. The sprites of the 2024 GameMaker game are in `origem/sprites`.

## The new powers (not in the published game yet)

Open `referencia/poderes.html` to play them, or add `?poderes` to `referencia/index.html`. Without it the reference game plays exactly like the published one, so the comparison tools still hold. After 10 grapes the bubble is ready, as before; from 11 to 20 the bar fills a second time, and then the same button gives the power of the world:

| World | Power | What it does |
|---|---|---|
| Desert | Pigeons | They carry Julia by the sweater over holes and cacti; pigeons that cross her path turn round and join (10 points and one more second each) |
| Ocean | Skewer | She rides a swordfish; the first three fish it touches stay on its bill (10, 20 and 30 points) |
| Forest | Vine | A vine grows in front of her and she runs along it; up and down choose where it grows |

The rules are in `referencia/powers.js`, the drawing on screen in `referencia/powers-draw.js` and the art in `tools/poderes/`, which `tools/sprites.py` puts in the sheet.

## How the course is made

`referencia/course.js` holds the rules (physics, course, collisions) and draws nothing. Each world is built in three steps:

1. The route: heights, holes, calm and hard stretches.
2. Obstacles, enemies and grapes, placed where the jump at that speed allows.
3. The ground piece of each block, chosen when both neighbours are known.

`referencia/game.js` draws, plays the sounds and reads touches and keys. In GameMaker, which is the game that ships, the same split is `scr_percurso` (rules and course), `scr_regras` (the game step), `scr_desenho`, `scr_toques` and `scr_som`.

## Tools

| Command | What it does |
|---|---|
| `python3 tools/sprites.py` | Builds `referencia/sprites.png` from the GameMaker sprites and the new drawings. Run it after changing any art (needs Pillow) |
| `python3 tools/skins.py` | Dresses Julia as things from the game (cactus, pigeon, anglerfish, ray, grapes, duck float) over the original drawings and writes one strip per movement to `origem/fatos/` (needs Pillow). They are not in the game yet |
| `node tools/powers.js 100` | Proves that every new power ends somewhere safe, over many courses |
| `node tools/power-film.js <folder> pidgeon\|skewer\|vine 5` | Saves a power being played, picture by picture (needs Playwright) |
| `node tools/check.js 500 14` | Proves that 500 courses of 14 worlds can be passed, and looks for wrong pieces and floating or buried things |
| `node tools/players.js 100` | Plays 100 games as a weak, a medium and a good player |
| `node tools/same.js` | Confirms that the reference game in the browser gives the same result as the proof (needs Playwright) |
| `node tools/hands.js` | Uses the reference game with real touches and keys (needs Playwright) |
| `node tools/shots.js` | Takes pictures at any point of a course (needs Playwright) |
| `python tools/gamemaker.py` | Rebuilds the GameMaker resources (sprites, sounds, object, scripts, room, project file) from `referencia/sprites.png`, the `.gml` files and the JavaScript in `extensions/`. Nothing in `sprites/` or any `.yy` is edited by hand |
| `powershell -File tools\compilar.ps1 [browser]` | Compiles the GameMaker project for Windows or for the browser without opening GameMaker (needs a signed-in GameMaker) |
| `python tools/pagina.py` | Turns the browser export into `web/`: page title, icons, install card, privacy page and the styles that make the game fill the screen |
| `powershell -File tools\testar.ps1 -Sementes 7,11 -Onde windows` (or `browser`) | Plays whole games in four screen shapes in the GameMaker game and in the reference, and compares every step and every picture |
| `node tools/prova.js` and `python tools/compara.py` | The pieces `testar.ps1` uses to compare the GameMaker game with the reference: generated courses, a whole game step by step, and a picture of each screen |

### Checking the GameMaker game

The game has a test mode switched on by the environment variable `JA_TEST`; results go to `%LOCALAPPDATA%\Ju_2_0`. In the browser there are no environment variables: `node tools/prova.js browser` puts them in a file next to the game for the length of the test, and takes the pictures itself.

| `JA_TEST` | What it does |
|---|---|
| `percursos` | Writes a summary of every generated course (`JA_SEMENTE` first seed, `JA_QUANTOS` how many, `JA_MUNDOS` worlds each), to compare with `node tools/prova.js percursos` |
| `fotos` | Plays the game scripted in `teste_guiao.txt` (made by `node tools/prova.js guiao`), saving a picture of each screen and the position at every step. Add `,comprido` for a long phone screen, `,alto` for a squarer window, `,toque` for the touch buttons |
| `maratona` | Plays `JA_QUANTOS` games in a row without drawing |

In the old Android app, `./gradlew bundleRelease` signs with the key described in `android/assinatura.properties` (`ficheiro`, `nome`, `senha`). Neither that file nor its key is in the repository. `android/teste.keystore` only signs test builds and must not be used for the Play Store.
