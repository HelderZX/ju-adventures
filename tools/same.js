// Confirma que o jogo no browser e a prova de passagem seguem as mesmas regras.
//
//     node tools/same.js [sementes] [mundos]
//
// Joga cada percurso no browser com os toques que tools/check.js encontrou e compara, passo a
// passo, a posição da Julia com a da prova. Tem de dar igual e de chegar viva ao fim.
'use strict'
const { chromium } = require('playwright')
const { Course, newJulia, stepJulia, TILE, JULIA_X } = require('../referencia/course.js')
const { open, plan } = require('./shots.js')

const [seeds = 12, legs = 8] = process.argv.slice(2).map(Number)

;(async () => {
  const browser = await chromium.launch()
  let bad = 0, steps = 0
  const one = async (seed) => {
    const { acts } = plan(seed, legs)
    const { page, errors } = await open(browser, 915, 412, seed % 2 === 0, seed)
    const seen = await page.evaluate((list) => {
      newGame()
      return list.map((a) => {
        game.safe = 0
        keys.up = !!a.up; keys.down = !!a.down; game.jump = !!a.jump; game.drop = !!a.drop
        step()
        return [game.scroll, game.j.y, game.dead ? game.why || 'morta' : '']
      })
    }, acts)
    await page.close()
    const course = new Course(seed)
    while (course.legs.length <= legs) course.addLeg()
    course.extend(course.legs[legs].from * TILE + 900)
    const j = newJulia()
    let scroll = 0
    const at = acts.findIndex((a, n) => {
      const v = course.speed(scroll + JULIA_X)
      scroll += v
      stepJulia(course, j, scroll, v, a)
      const [s, y, dead] = seen[n]
      return dead || Math.abs(s - scroll) > 1e-6 || Math.abs(y - j.y) > 1e-6
    })
    steps += acts.length
    if (at >= 0 || errors.length) { bad++; console.log('semente', seed, 'passo', at, seen[at], [scroll, j.y, j.state], errors) }
  }
  for (let n = 0; n < seeds; n += 4) await Promise.all([0, 1, 2, 3].filter((k) => n + k < seeds).map((k) => one(n + k + 1)))
  await browser.close()
  console.log(`${seeds} percursos, ${steps} passos no browser: ${bad} diferentes da prova`)
  process.exit(bad ? 1 : 0)
})()
