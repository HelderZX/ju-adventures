// Filma um poder no jogo a sério, quadro a quadro, com alguém a virar para onde há uvas (ou peixes).
//
//     node tools/power-film.js <pasta> <pidgeon|skewer|vine> [semente] [passos] [de quantos em quantos]
'use strict'
const fs = require('fs')
const { chromium } = require('playwright')
const { open } = require('./shots.js')

const WORLD = { pidgeon: 4, skewer: 1, vine: 2 }
const [,, out, name, seed = 7, steps = 620, every = 3] = process.argv
;(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] })
  const { page, errors } = await open(browser, 860, 464, false, seed + '&poderes')
  fs.mkdirSync(out, { recursive: true })
  await page.evaluate((n) => {
    newGame()
    const { course } = game
    while (course.legs.length <= n + 1) course.addLeg()
    const leg = course.legs[n]
    game.world = n
    let k = leg.from + 14
    while (!leg.sea && !calm(course, k * TILE, (k + 7) * TILE)) k++
    game.scroll = k * TILE
    game.cam = landTop()
    game.power = GRAPES_TO_WORLD_POWER
    game.j.y = leg.sea ? course.laneAt(leg, game.scroll + JULIA_X) : course.highest(game.scroll, game.scroll + 90) - 17
    if (leg.sea) { game.j.state = 'swim'; game.j.ground = false; game.cam = SEA }
    for (const t of course.things) if (t.type !== 'grape' && t.x > game.scroll && t.x < game.scroll + 200) t.gone = true
  }, WORLD[name])
  for (let k = 0; k * every < +steps; k++) {
    const png = await page.evaluate(({ every, start }) => {
      for (let i = 0; i < every; i++) {
        const g = game
        const x = g.scroll + g.j.x
        if (start + i === 24) usePower()
        const reach = g.pw && g.pw.name === 'vine' ? TIP : 0
        const want = g.course.things.find((t) => !t.gone && t.x > x + reach + 14 && t.x < x + reach + 240 &&
          (g.pw && g.pw.name === 'skewer' ? t.type === 'enemy' : t.type === 'grape' || (g.pw && t.name === 'pidgeon')))
        const y = !want ? 0 : (want.type === 'enemy' ? enemyAt(want, g.scroll + JULIA_X).y : want.y) - (reach ? vineAt(g.pw, vineEnd(g.pw)) - 17 : g.j.y)
        keys.up = !!want && y < -7
        keys.down = !!want && y > 7
        if (!g.pw && g.course.legAt(x).sea === false) keys.up = keys.down = false
        step()
      }
      render()
      return page.toDataURL().split(',')[1]
    }, { every: +every, start: k * every })
    fs.writeFileSync(`${out}/${String(k).padStart(4, '0')}.png`, Buffer.from(png, 'base64'))
  }
  console.log(name, errors.length ? errors : 'sem erros', await page.evaluate(() => ({ morta: game.dead, porque: game.why, bonus: game.bonus, uvas: game.grapes, poder: !!game.pw })))
  await browser.close()
})()
