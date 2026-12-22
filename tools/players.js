// Simula pessoas a jogar, para ver quanto duram as partidas e do que morrem.
//
//     node tools/players.js [partidas por nível]
//
// Cada jogador vê o perigo com antecedência, escolhe o meio da janela em que o salto resulta e falha
// esse instante por uns passos, ao acaso. De vez em quando distrai-se e nem reage. Na água corrige o
// rumo de tantos em tantos passos, com pontaria pior ou melhor. As regras são as do jogo.
'use strict'
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads')
const os = require('os')
const path = require('path')
const G = require(path.join(__dirname, '../referencia/course.js'))
const { Course, TILE, SEA, JULIA_X, GRAPES_TO_POWER, BUBBLE_TIME } = G

const LEVELS = {
  fraco: { miss: 5.5, lapse: 0.06, every: 16, sight: 42, aim: 11, bubble: 0.004 },
  médio: { miss: 3.8, lapse: 0.022, every: 10, sight: 60, aim: 6, bubble: 0.012 },
  bom: { miss: 2.1, lapse: 0.005, every: 6, sight: 80, aim: 3, bubble: 0.03 },
}
const LIMIT = 60 * 60 * 10 // dez minutos

function play(seed, who) {
  const course = new Course(seed)
  const rnd = G.random(seed * 7 + who.miss * 1000)
  const normal = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd())
  const j = G.newJulia()
  let scroll = 0
  let grapes = 0
  let power = 0
  let safe = 0
  let bubbles = 0
  let plan = null
  let target = null

  const danger = (jj, s) => G.touching(course, jj, s, 0).find((t) => t.type !== 'grape')

  // Corre para a frente sem ninguém mexer, com um salto ao fim de d passos
  const ahead = (d, frames, past = 0) => {
    const jj = { ...j }
    let s = scroll
    let landed = -1
    for (let k = 0; k < frames; k++) {
      const v = course.speed(s + JULIA_X)
      s += v
      const what = G.stepJulia(course, jj, s, v, k === d ? { jump: true } : {})
      if (jj.dead || jj.x < Math.min(j.x, JULIA_X) - 9 || (!jj.bubble && (danger(jj, s) || (jj.y > SEA - 14 && !course.legAt(s + jj.x).sea)))) return k
      if (what === 'splash') return Infinity
      if (what === 'land' && k > d) landed = k
      if (landed >= 0 && k > landed + 6 && k > past + 4) return Infinity
    }
    return Infinity
  }

  const steer = () => {
    let best = null
    const now = scroll + JULIA_X
    const near = course.things.slice(G.firstAt(course.things, now), G.firstAt(course.things, now + 260)).filter((t) => t.type === 'grape' && !t.gone)
    const floor = course.highest(now, now + 200) - 14
    for (let y = SEA + 14; y <= floor; y += 9) {
      const jj = { ...j, bubble: 0 }
      let s = scroll
      let k = 0
      let tight = 0
      for (; k < who.sight; k++) {
        const v = course.speed(s + JULIA_X)
        s += v
        G.stepJulia(course, jj, s, v, { up: jj.y > y + 4, down: jj.y < y - 4 })
        if (jj.state !== 'swim') { k = who.sight; break }
        if (danger(jj, s)) break
        if (k % 3 === 0 && G.touching(course, jj, s, 9).some((t) => t.type !== 'grape')) tight++
      }
      const food = near.reduce((sum, t) => sum + Math.max(0, 14 - Math.abs(t.y - y)), 0)
      const score = k * 10 - tight * 12 - Math.abs(y - j.y) * 0.25 - Math.abs(y - (SEA + 95)) * 0.1 + food
      if (!best || score > best.score) best = { y, score }
    }
    return (best ? best.y : j.y) + normal() * who.aim
  }

  for (let n = 1; n < LIMIT; n++) {
    course.extend(scroll + 1200)
    const input = {}
    if (j.state === 'swim') {
      plan = null
      if (n % who.every === 0 || target === null) target = rnd() < who.lapse ? target : steer()
      if (target !== null) { input.up = j.y > target + 4; input.down = j.y < target - 4 }
    } else {
      target = null
      if (j.ground && !plan && ahead(-1, 55) < Infinity) {
        const end = ahead(-1, 55)
        let a = -1
        let b = -1
        for (let d = 0; d <= end; d++) {
          if (ahead(d, 130, end) === Infinity) { if (a < 0) a = d; b = d } else if (a >= 0) break
        }
        if (process.env.JANELAS) console.log('janela', a < 0 ? 0 : b - a + 1, course.legAt(scroll + 64).n)
        if (a < 0) a = b = Math.max(0, end - 8)
        const mid = Math.min((a + b) / 2, a + 12)
        plan = { at: n + Math.max(0, Math.round((rnd() < who.lapse ? b + 6 : mid) + normal() * who.miss)) }
      }
      if (plan && n >= plan.at) { input.jump = true; plan = null }
    }
    const bubbled = j.bubble > 0
    const v = course.speed(scroll + JULIA_X)
    scroll += v
    G.stepJulia(course, j, scroll, v, input)
    if (bubbled && !j.bubble) safe = 45
    if (safe) safe--
    for (const t of G.touching(course, j, scroll, 0)) if (t.type === 'grape') { t.gone = true; grapes++; if (!j.bubble && power < GRAPES_TO_POWER) power++ }
    let why = j.dead
    for (const t of G.touching(course, j, scroll, j.bubble ? 9 : 0)) {
      if (t.type === 'grape') continue
      if (j.bubble) t.gone = true
      else if (!safe) why = t.type === 'enemy' ? (t.name === 'pidgeon' ? 'pombo' : 'peixe') : course.legAt(t.x).sea ? 'coral' : 'obstáculo'
    }
    if (power >= GRAPES_TO_POWER && !j.bubble && rnd() < who.bubble) { power = 0; j.bubble = BUBBLE_TIME; bubbles++ }
    if (why) return { time: n / 60, why: { hole: 'buraco', step: 'degrau' }[why] || why, world: course.legAt(scroll + JULIA_X).n, grapes, bubbles, points: Math.floor(scroll / 16) + grapes * 5 }
  }
  return { time: LIMIT / 60, why: 'chegou aos 10 minutos', world: 99, grapes, bubbles, points: Math.floor(scroll / 16) + grapes * 5 }
}

if (!isMainThread) {
  const { from, count } = workerData
  const out = {}
  for (const k in LEVELS) out[k] = Array.from({ length: count }, (_, i) => play(from + i, LEVELS[k]))
  parentPort.postMessage(out)
} else {
  const count = +(process.argv[2] || 200)
  const cores = os.cpus().length
  const all = []
  for (let c = 0; c < cores; c++) {
    const a = 50001 + Math.floor(count * c / cores)
    const b = 50001 + Math.floor(count * (c + 1) / cores)
    new Worker(__filename, { workerData: { from: a, count: b - a } }).on('message', (m) => {
      all.push(m)
      if (all.length < cores) return
      for (const k in LEVELS) {
        const list = all.flatMap((m2) => m2[k])
        const q = (key, p) => Math.round(list.map((r) => r[key]).sort((x, y) => x - y)[Math.floor((list.length - 1) * p)])
        const why = {}
        const where = {}
        for (const r of list) {
          why[r.why] = (why[r.why] || 0) + 1
          const w = r.world === 99 ? 'fim' : `${r.world + 1}.º ${G.WORLDS[r.world % 4]}`
          where[w] = (where[w] || 0) + 1
        }
        const show = (o) => Object.entries(o).sort((x, y) => y[1] - x[1]).map(([n, v]) => `${n} ${Math.round(v / list.length * 100)}%`).join(', ')
        console.log(`\n${k}: ${list.length} partidas`)
        console.log(`  duração: metade passa dos ${q('time', 0.5)} s (um quarto fica abaixo de ${q('time', 0.25)} s, um quarto acima de ${q('time', 0.75)} s)`)
        console.log(`  pontos ${q('points', 0.5)}, uvas ${q('grapes', 0.5)}, bolhas ${q('bubbles', 0.5)}`)
        console.log(`  morre de: ${show(why)}`)
        console.log(`  onde: ${show(where)}`)
      }
    })
  }
}
