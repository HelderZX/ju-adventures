// Imagens do jogo a sério, para ver com os olhos.
//
//     node tools/shots.js <pasta> <largura> <altura> <toque 0|1> <semente> <passo> [passo...]
//
// A partida é jogada pelos toques que tools/check.js encontrou, por isso chega sempre ao fim.
// Um passo pode ser "ocean", "florest", "desert:2"... mais ou menos passos: "ocean-40", "florest+300".
'use strict'
const path = require('path')
const { pathToFileURL } = require('url')
const { chromium } = require('playwright')
const { Course, TILE, JULIA_X } = require('../referencia/course.js')
const { passable } = require('./check.js')

async function open(browser, w, h, touch, seed) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, deviceScaleFactor: touch ? 2 : 1 })
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()))
  await page.goto(pathToFileURL(path.join(__dirname, '../referencia/index.html')).href + '?semente=' + seed)
  await page.waitForFunction(() => sheet.complete && frame > 2)
  await page.evaluate((t) => { window.requestAnimationFrame = () => 0; touchMode = t; resize() }, touch)
  // A imagem que já estava pedida ainda corre: sem esta espera, dava passos a mais à partida
  await page.waitForTimeout(120)
  return { page, errors }
}

function plan(seed, legs = 6) {
  const course = new Course(seed)
  while (course.legs.length <= legs) course.addLeg()
  course.extend(course.legs[legs].from * TILE + 900)
  const { acts } = passable(course, legs, 0, true)
  // Em que passo começa cada mundo
  const starts = {}
  let s = 0
  acts.forEach((_, n) => {
    const leg = course.legAt(s + JULIA_X)
    if (!(leg.n in starts)) starts[leg.n] = n
    s += course.speed(s + JULIA_X)
  })
  const at = (name) => {
    const m = /^([a-z]+)?(?::(\d))?([+-]?\d+)?$/.exec(name)
    if (!m[1]) return +m[3]
    const legsOf = course.legs.filter((l) => l.world === m[1])
    return starts[legsOf[(m[2] || 1) - 1].n] + (+m[3] || 0)
  }
  return { acts, at }
}

const playTo = (page, acts) => page.evaluate((list) => {
  for (const a of list) {
    game.safe = 0
    keys.up = !!a.up; keys.down = !!a.down; game.jump = !!a.jump; game.drop = !!a.drop
    step()
  }
  keys.up = keys.down = false
  render()
}, acts)

module.exports = { open, plan, playTo }

if (require.main === module) (async () => {
  const [,, out, w, h, touch, seed, ...names] = process.argv
  const browser = await chromium.launch()
  const { page, errors } = await open(browser, +w, +h, touch === '1', +seed)
  await page.evaluate(() => { render() })
  await page.screenshot({ path: `${out}/menu.png` })
  const { acts, at } = plan(+seed)
  await page.evaluate(() => newGame())
  let done = 0
  for (const name of names) {
    const n = at(name)
    await playTo(page, acts.slice(done, n))
    done = n
    await page.screenshot({ path: `${out}/${name.replace(':', '')}.png` })
  }
  console.log(errors.length ? errors : 'sem erros', await page.evaluate(() => ({ morta: game.dead, porque: game.why, passos: game.steps, viewW, viewH })))
  await browser.close()
})()
