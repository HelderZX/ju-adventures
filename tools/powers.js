// Prova que os poderes deixam sempre a Julia num sítio seguro.
//
//     node tools/powers.js [percursos] [primeiro]
//
// Para ir mais depressa correm-se várias partes ao mesmo tempo, cada uma com o seu primeiro percurso.
//
// Usa cada poder em muitos sítios, com quem joga a virar ao acaso, e confirma: a Julia nunca toca no
// chão nem num obstáculo enquanto voa ou corre na parreira, o poder acaba, e ao acabar há tempo para reagir.
'use strict'
const G = Object.assign(globalThis, require('../referencia/course.js'))
globalThis.GRAVITY = 0.25
globalThis.clamp = (v, a, b) => Math.max(a, Math.min(b, v))
globalThis.mix = (a, b, t) => a + (b - a) * t
globalThis.smooth = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t) }
const P = require('../referencia/powers.js')

const seeds = +process.argv[2] || 100
const first = +process.argv[3] || 1
const out = {}
for (let seed = first; seed < first + seeds; seed++) {
  const rnd = G.random(seed * 77)
  const course = new G.Course(seed)
  while (course.legs.length <= 12) course.addLeg()
  for (let n = 0; n < 12; n++) {
    const leg = course.legs[n]
    const j = G.newJulia()
    let scroll = (leg.from + 6 + rnd() * leg.size * 0.7) * G.TILE - j.x
    course.extend(scroll + 1100)
    let v = course.speed(scroll + G.JULIA_X)
    if (leg.sea) { j.state = 'swim'; j.y = course.laneAt(leg, scroll + j.x) } else {
      const s = course.surface(scroll + j.x)
      j.y = (s === null ? G.GROUND : s) - 17 - rnd() * 40
      j.ground = false
      j.state = 'jump'
    }
    const name = P.worldPower(course, j, scroll + j.x, v)
    if (!name) continue
    const r = out[name] = out[name] || { usos: 0, chão: 0, obstáculo: 0, semFim: 0, longo: 0, fimMau: 0, solavanco: 0, uvas: 0, primeiros: 0 }
    r.usos++
    const p = P.startPower(course, j, scroll, v)
    let steer = 0
    let what = ''
    let before = j.y
    while (what !== 'end' && p.t < 1500) {
      if (rnd() < 0.05) steer = Math.floor(rnd() * 3) - 1
      course.extend(scroll + 1100)
      v = course.speed(scroll + G.JULIA_X)
      scroll += v
      what = P.stepPower(course, j, scroll, v, { up: steer < 0, down: steer > 0 }, p)
      const hits = G.touching(course, j, scroll)
      for (const t of hits) if (t.type === 'grape') { t.gone = true; r.uvas++ }
      if (name === 'skewer' || what === 'end') continue
      const s = course.highest(scroll + j.x - 5, scroll + j.x + 5)
      if (s !== null && j.y + 15 > s) p.t < 40 ? r.primeiros++ : r.chão++
      if (hits.some((t) => t.type === 'obstacle')) p.t < 40 ? r.primeiros++ : r.obstáculo++
      if (Math.abs(j.y - before) > 5.5) r.solavanco++
      before = j.y
    }
    if (what !== 'end') { r.semFim++; continue }
    r.longo = Math.max(r.longo, p.t)
    if (name === 'skewer') continue
    // Sem tocar em nada, 25 passos depois de pousar continua viva
    let since = -1
    for (let k = 0; k < 140 && since < 25; k++) {
      v = course.speed(scroll + G.JULIA_X)
      scroll += v
      if (stepJulia(course, j, scroll, v, {}) === 'splash') break
      if (j.ground) since++
      if (j.dead || (since > 0 && touching(course, j, scroll).some((t) => t.type === 'obstacle'))) { r.fimMau++; break }
    }
  }
}
console.table(out)
if (Object.values(out).some((r) => r.chão || r.obstáculo || r.semFim || r.fimMau)) process.exit(1)
