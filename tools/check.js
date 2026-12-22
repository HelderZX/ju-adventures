// Prova que os percursos têm passagem, com as regras verdadeiras do jogo (referencia/course.js).
//
//     node tools/check.js [percursos] [mundos por percurso] [primeira semente]
//
// Em cada percurso procura uma sequência de toques que leve a Julia do princípio ao fim. Procura-a
// duas vezes: com as caixas de choque do jogo, e com 3 pixels a mais em toda a volta da Julia,
// para garantir que a passagem não é à justa. Confirma também o desenho do chão e a posição das coisas.
'use strict'
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads')
const os = require('os')
const path = require('path')
const G = require(path.join(__dirname, '../referencia/course.js'))
const { Course, TILE, SEA, GROUND, STEP, JULIA_X, OBSTACLES, ENEMIES } = G

const ACTIONS = {
  land: [{}, { jump: true }, { drop: true, down: true }],
  swim: [{}, { up: true }, { down: true }],
}

// Procura em profundidade: experimenta não fazer nada, e quando morre volta atrás e tenta outra coisa
// Com route, devolve também os toques, passo a passo, para se poder ver a partida.
function passable(course, legs, margin, route) {
  const last = course.legs[legs]
  const goal = last.from * TILE + 7 * TILE
  const scrolls = [0]
  const speeds = [0]
  while (scrolls[scrolls.length - 1] + JULIA_X < goal) {
    const s = scrolls[scrolls.length - 1]
    const v = course.speed(s + JULIA_X)
    speeds.push(v)
    scrolls.push(s + v)
  }
  const end = scrolls.length - 1
  const seen = new Set()
  const stack = [{ n: 0, j: G.newJulia(), from: null, act: null }]
  let deepest = 0
  let tries = 0
  while (stack.length) {
    const here = stack.pop()
    const { n, j } = here
    if (n > deepest) deepest = n
    if (n === end) {
      const acts = []
      if (route) for (let p = here; p.from; p = p.from) acts.push(p.act)
      return { ok: true, tries, acts: acts.reverse() }
    }
    if (++tries > 6e6) return { ok: false, tries, x: scrolls[deepest] + JULIA_X, gaveUp: true }
    const wet = j.state === 'swim' || j.state === 'lift'
    let list = wet ? ACTIONS.swim : ACTIONS.land
    if (wet) {
      const leg = course.legAt(scrolls[n] + JULIA_X)
      if (j.state === 'lift') list = [ACTIONS.swim[0]]
      else { // primeiro a tecla que leva ao canal
        const off = course.laneAt(leg, scrolls[n] + JULIA_X + 14) - j.y - j.vy * 2
        const first = off > 3 ? 2 : off < -3 ? 1 : 0
        list = [list[first], ...list.filter((_, i) => i !== first)]
      }
    } else if (!j.ground && j.coyote === 0) list = [ACTIONS.land[0], ACTIONS.land[2]]
    else if (j.ground) list = [ACTIONS.land[0], ACTIONS.land[1]]
    for (let k = list.length - 1; k >= 0; k--) {
      const next = { ...j }
      G.stepJulia(course, next, scrolls[n + 1], speeds[n + 1], list[k])
      if (next.dead || G.touching(course, next, scrolls[n + 1], margin).some((t) => t.type !== 'grape')) continue
      const fine = wet ? 1 : 4
      const key = (n + 1) + '|' + next.state + Math.round(next.y * fine) + '|' + Math.round(next.vy * fine) + '|' + Math.round(next.x) + '|' + next.coyote
      if (seen.has(key)) continue
      seen.add(key)
      stack.push({ n: n + 1, j: next, from: route ? here : null, act: route ? list[k] : null })
    }
  }
  return { ok: false, tries, x: scrolls[deepest] + JULIA_X }
}

// Peças, falhas no chão e coisas fora do sítio
function faults(course, legs) {
  const out = []
  const end = course.legs[legs].from
  const say = (what, x) => out.push(`${what} no bloco ${Math.floor(x / TILE)}`)
  for (let n = 0; n <= legs; n++) {
    const leg = course.legs[n]
    if (course.levels[leg.from] !== 0 || (n < legs && course.levels[leg.to - 1] !== 0)) say('margem a altura errada', leg.from * TILE)
    if (n && leg.from !== course.legs[n - 1].to) say('falha entre mundos', leg.from * TILE)
  }
  for (let i = 0; i < end; i++) {
    const p = course.piece(i)
    const leg = course.legAt(i * TILE)
    const level = course.levels[i]
    if (level === undefined) { say('bloco por criar', i * TILE); continue }
    if (level === null) {
      if (leg.sea) say('buraco no mar', i * TILE)
      continue
    }
    if (!Number.isInteger(level) || level < 0 || level > 3) say('altura impossível', i * TILE)
    const next = course.levels[i + 1]
    const other = course.legAt((i + 1) * TILE) !== leg
    if (!other && next !== null && Math.abs(next - level) > 1) say('degrau alto demais', i * TILE)
    // O que a peça diz ter ao lado tem de ser o que lá está
    for (const [side, j] of [['left', i - 1], ['right', i + 1]]) {
      const [kind, stain] = p[side]
      const n = course.level(j)
      const same = j < 0 || course.legAt(j * TILE) === leg
      const want = !same ? (leg.sea ? 'flat' : 'cliff') : n === null ? 'cliff' : n < level ? 'step' : 'flat'
      if (kind !== want) say(`peça trocada (${kind} em vez de ${want})`, i * TILE)
      if (kind !== 'flat' && stain === 'in') say('mancha cortada', i * TILE)
      const q = same && j >= 0 ? course.piece(j) : null
      if (q && n === level) {
        const back = q[side === 'left' ? 'right' : 'left'][1]
        if ((stain === 'in') !== (back === 'in')) say('mancha cortada', i * TILE)
      }
      if (kind === 'step' && level === 0) say('degrau no nível 0', i * TILE)
    }
  }
  const solid = course.things.filter((t) => t.type === 'obstacle')
  const near = (x, reach) => solid.slice(G.firstAt(solid, x - reach), G.firstAt(solid, x + reach))
  const boxOf = (t) => OBSTACLES[t.world][t.kind]
  for (const t of course.things) {
    if (t.x >= end * TILE) break
    const s = course.surface(t.x)
    if (t.type === 'obstacle') {
      if (s === null) say('obstáculo sobre um buraco', t.x)
      if (t.y !== s) say('obstáculo a flutuar ou enterrado', t.x)
      for (const dx of [-10, 10]) if (course.surface(t.x + dx) !== s) say('obstáculo na ponta de um bloco', t.x)
      if (t.world !== course.legAt(t.x).world) say('obstáculo de outro mundo', t.x)
    } else if (t.type === 'grape') {
      for (const dx of [-7, 0, 7]) {
        const g = course.surface(t.x + dx)
        if (g !== null && t.y + 7 > g - 3) say('uva enterrada', t.x)
      }
      if (t.y < 40 || (course.legAt(t.x).sea ? t.y < SEA + 8 : t.y > GROUND)) say('uva fora do alcance', t.x)
      for (const o of near(t.x, 30)) {
        if (o.type !== 'obstacle') continue
        const b = boxOf(o)
        if (t.x + 7 > o.x + b[0] && t.x - 7 < o.x + b[2] && t.y + 7 > o.y + b[1]) say('uva dentro de um obstáculo', t.x)
      }
    } else if (t.type === 'decor') {
      if (s === null || t.y > s || t.y < s - 6) say('enfeite fora do chão', t.x)
    } else {
      const kind = ENEMIES[t.name]
      if ((t.name === 'pidgeon') === course.legAt(t.x).sea) say('inimigo no mundo errado', t.x)
      for (let ahead = 480; ahead > -80; ahead -= 4) {
        const at = G.enemyAt(t, t.x - ahead)
        const from = t.x - ahead - JULIA_X
        if (at.x > from + 520 || at.x < from) continue
        const g = course.surface(at.x)
        const sea = course.legAt(at.x).sea
        if (t.name !== 'pidgeon' && !sea) { say('peixe em terra', t.x); break }
        if (g !== null && (t.name === 'pidgeon') !== sea && at.y + kind.box[3] > g) { say('inimigo dentro do chão', t.x); break }
        if (sea && t.name !== 'pidgeon' && at.y + kind.box[1] < SEA) { say('peixe fora de água', t.x); break }
        let hit = false
        for (const o of near(at.x, 50)) {
          if (o.type !== 'obstacle') continue
          const b = boxOf(o)
          if (at.x + kind.box[2] > o.x + b[0] && at.x + kind.box[0] < o.x + b[2] && at.y + kind.box[3] > o.y + b[1]) hit = true
        }
        if (hit) { say('inimigo atravessa um obstáculo', t.x); break }
      }
    }
  }
  // As uvas têm de mostrar o caminho do salto: não chega não estarem mal postas, têm de existir
  const lands = course.legs.slice(0, legs).filter((l) => !l.sea).length
  const arcs = course.things.filter((t) => t.type === 'grape' && t.x < end * TILE && inArc(course, t)).length
  if (arcs < lands * 2) say('quase sem uvas nos saltos', 0)
  return out
}

function inArc(course, t) {
  const s = course.surface(t.x)
  return !course.legAt(t.x).sea && (s === null || s - t.y > 19)
}

// Estraga percursos de propósito, para saber que o verificador dá mesmo pelos defeitos
function selfTest() {
  const make = (spoil) => {
    const c = new Course(77)
    while (c.legs.length <= 3) c.addLeg()
    c.extend(c.legs[3].from * TILE + 900)
    spoil(c)
    return c
  }
  const wall = (c, x, from, to) => { for (let y = from; y <= to; y += 12) c.things.push({ type: 'obstacle', world: 'desert', kind: 1, x, y }); c.things.sort((a, b) => a.x - b.x) }
  const cases = {
    'percurso bom': [make(() => {}), true, 0],
    'buraco largo demais': [make((c) => { for (let i = 14; i < 22; i++) c.levels[i] = null }), false, null],
    'parede sem passagem em terra': [make((c) => wall(c, 14 * TILE, 60, 209)), false, null],
    'parede sem passagem no mar': [make((c) => wall(c, (c.legs[1].from + 14) * TILE, SEA, SEA + 209)), false, null],
    'falha no chão': [make((c) => { c.levels[50] = undefined }), null, 1],
    'peça trocada': [make((c) => { const old = c.piece.bind(c); c.piece = (i) => { const p = old(i); if (i === 5) p.left = ['cliff', '']; return p } }), null, 1],
    'obstáculo a flutuar': [make((c) => { c.things.find((t) => t.type === 'obstacle').y -= 6 }), null, 1],
    'sem uvas nos saltos': [make((c) => { c.things = c.things.filter((t) => t.type !== 'grape' || !inArc(c, t)) }), null, 1],
    'uva enterrada': [make((c) => { c.things.find((t) => t.type === 'grape').y += 90 }), null, 1],
  }
  const wrong = []
  for (const [name, [c, ok, bad]] of Object.entries(cases)) {
    if (ok !== null && passable(c, 3, 0).ok !== ok) wrong.push(name)
    if (bad !== null && (faults(c, 3).length > 0) !== (bad > 0)) wrong.push(name)
  }
  console.log(wrong.length ? `O VERIFICADOR FALHA EM: ${wrong.join(', ')}` : `Verificador: apanhou os ${Object.keys(cases).length - 1} percursos estragados de propósito`)
  return wrong.length === 0
}

function run({ from, count, legs }) {
  const r = { courses: 0, failed: [], tight: [], faults: [], blocks: 0, things: 0, frames: 0, worlds: {} }
  for (let seed = from; seed < from + count; seed++) {
    const course = new Course(seed)
    while (course.legs.length <= legs) course.addLeg()
    course.extend(course.legs[legs].from * TILE + 900)
    r.courses++
    const real = passable(course, legs, 0)
    if (!real.ok) r.failed.push({ seed, x: Math.round(real.x), world: course.legAt(real.x).world, leg: course.legAt(real.x).n, gaveUp: real.gaveUp })
    const wide = passable(course, legs, 3)
    if (!wide.ok) r.tight.push({ seed, x: Math.round(wide.x), world: course.legAt(wide.x).world, leg: course.legAt(wide.x).n, gaveUp: wide.gaveUp })
    for (const f of faults(course, legs)) r.faults.push(`${seed}: ${f}`)
    r.blocks += course.legs[legs].from
    r.things += course.things.length
    for (let n = 0; n < legs; n++) {
      const l = course.legs[n]
      const k = `${l.world} ${l.speed}`
      r.worlds[k] = (r.worlds[k] || 0) + 1
    }
    if (parentPort) parentPort.postMessage({ tick: 1 })
  }
  return r
}

if (!isMainThread) parentPort.postMessage({ done: run(workerData) })
else if (require.main === module) {
  if (!selfTest()) process.exit(1)
  const count = +(process.argv[2] || 200)
  const legs = +(process.argv[3] || 12)
  const from = +(process.argv[4] || 1)
  const cores = Math.min(count, os.cpus().length)
  const all = []
  let ticks = 0
  const start = Date.now()
  for (let c = 0; c < cores; c++) {
    const a = from + Math.floor(count * c / cores)
    const b = from + Math.floor(count * (c + 1) / cores)
    new Worker(__filename, { workerData: { from: a, count: b - a, legs } }).on('message', (m) => {
      if (m.tick) { if (++ticks % 250 === 0) console.error(`${ticks}/${count}`); return }
      all.push(m.done)
      if (all.length < cores) return
      const sum = (k) => all.reduce((s, r) => s + r[k], 0)
      const join = (k) => all.flatMap((r) => r[k])
      const worlds = {}
      for (const r of all) for (const k in r.worlds) worlds[k] = (worlds[k] || 0) + r.worlds[k]
      console.log(`Percursos: ${sum('courses')}, cada um com ${legs} mundos seguidos (${sum('courses') * legs} mundos, ${sum('blocks')} blocos, ${sum('things')} coisas)`)
      console.log('Mundos por velocidade:', worlds)
      console.log(`Sem passagem: ${join('failed').length}`, join('failed').slice(0, 10))
      console.log(`Sem passagem com 3 pixels de folga: ${join('tight').length}`, join('tight').slice(0, 10))
      const f = join('faults')
      const kinds = {}
      for (const t of f) { const k = t.replace(/^\d+: /, '').replace(/ no bloco.*/, ''); kinds[k] = (kinds[k] || 0) + 1 }
      console.log(`Defeitos no terreno: ${f.length}`, kinds, f.slice(0, 8))
      console.log(`${Math.round((Date.now() - start) / 1000)} s`)
      process.exitCode = join('failed').length || join('tight').length || f.length ? 1 : 0
    })
  }
}

module.exports = { passable, faults }
