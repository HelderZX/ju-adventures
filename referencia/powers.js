// Os poderes de cada mundo: regras, sem desenho. Só entram no jogo com ?poderes no endereço, porque o
// jogo do GameMaker ainda não os tem e a referência serve para comparar com ele.
//   deserto   pidgeon  os pombos levam a Julia pelo ar; os que se cruzarem com ela juntam-se ao bando
//   mar       skewer   monta um espadarte e enfia no bico os três primeiros peixes que apanhar
//   floresta  vine     uma parreira cresce à frente dela; quem joga escolhe por onde
'use strict'

const POWER_TIME = 480
const POWER_OF = { desert: 'pidgeon', ocean: 'skewer', florest: 'vine' }
const GRAPES_TO_WORLD_POWER = 20
const ARRIVE = 18 // passos até os bichos chegarem à Julia
const CLEAR = 22 // folga por cima do chão, para passar todos os obstáculos
const TIP = 96 // quanto a ponta da parreira vai à frente da Julia
const ROOT = [24, 17] // onde a raiz larga o caule, a contar do sítio onde nasce
const VINE_STEP = 2 // largura de cada coluna da parreira
const FLOCK = 7
const SKEWER = 3

// Onde acaba o mundo que está em x
function legEnd(course, x) {
  const next = course.legs[course.legAt(x).n + 1]
  return next ? next.from * TILE : Infinity
}

// Já perto do fim do mundo não vale a pena: o botão volta a dar a bolha
function worldPower(course, j, x, v) {
  if (course.legAt(x).sea !== (j.state === 'swim')) return null
  return legEnd(course, x) - x > (course.legAt(x).sea ? 380 : 300) * v ? POWER_OF[course.legAt(x).world] : null
}

function startPower(course, j, scroll, v) {
  const x = scroll + j.x
  const name = worldPower(course, j, x, v)
  const p = { name, left: POWER_TIME, t: 0, ending: false, flock: 3, joined: 0, skewer: [], stab: -1, path: [], from: x, rooted: j.ground, lead: 0 }
  // A raiz rebenta um pouco à frente, para o caule já lá estar quando a Julia lhe chega
  if (p.rooted && calm(course, x, x + 14 * v + 30)) p.lead = Math.round(14 * v / VINE_STEP) * VINE_STEP
  if (name === 'vine') p.path.push(j.y + 17)
  if (name !== 'skewer') { j.ground = false; j.buffer = 0; j.coyote = 0; j.lift = null }
  if (name === 'pidgeon') { j.state = 'fly'; visitors(course, x, v); trail(course, x + 170 * v, 5, v, (y) => clamp(y - 48, 104, 150)) }
  if (name === 'vine') { j.state = 'run'; trail(course, x + 130 * v, 5, v, (y) => clamp(y - 58, 90, 150)) }
  return p
}

// Pombos de frente, para haver sempre quem se junte ao bando antes de o poder acabar
function visitors(course, x, v) {
  for (let k = 0; k < 3; k++) {
    const at = x + (150 + k * 105) * v
    const y = course.highest(at - 40, at + 40)
    if (y !== null) course.enemy('pidgeon', at, clamp(y - 66 + (k % 2) * 22, 100, 160), 'level')
  }
}

// Uvas no ar, em grupos ora altos ora baixos, para haver para onde ir
function trail(course, from, groups, v, height) {
  for (let k = 0; k < groups; k++) {
    for (let i = 0; i < 4; i++) {
      const x = from + k * 74 * v + i * 22
      const y = course.highest(x - 60, x + 60)
      if (y === null) continue
      const g = { type: 'grape', x, y: height(y) + (k % 2 ? 24 : -8) - Math.round(Math.sin(i / 3 * Math.PI) * 7) }
      if (course.roomFor(g)) course.things.push(g)
    }
  }
  course.things.sort((a, b) => a.x - b.x)
}

// Um passo com um poder. Devolve 'end' quando acabou e a Julia volta a estar por conta dela.
function stepPower(course, j, scroll, v, input, p) {
  p.t++
  if (p.left > 0) p.left--
  j.x = mix(j.x, JULIA_X, 0.05)
  const x = scroll + j.x
  if (p.stab >= 0 && (p.stab = p.stab < 1 ? Math.min(0.99, p.stab + 0.1) : p.stab + 0.2) >= 5) p.stab = -1
  const steer = (input.down ? 1 : 0) - (input.up ? 1 : 0)
  if (p.name === 'pidgeon') return stepFlight(course, j, x, v, steer, p)
  if (p.name === 'vine') return stepVine(course, j, x, v, steer, p)
  const what = stepJulia(course, j, scroll, v, input)
  // A barriga do espadarte não raspa no fundo
  const floor = course.highest(x - 24, x + 60)
  if (j.state === 'swim' && floor !== null && j.y > floor - 31) { j.y = Math.max(floor - 31, j.y - 3.2 - Math.max(0, j.vy)); j.vy = Math.min(0, j.vy) }
  return j.state !== 'swim' || !p.left ? 'end' : what
}

// Pombos de frente que já ouvem o bando: dão a volta ainda longe da Julia
function pigeonsNear(course, j, scroll) {
  const x = scroll + j.x
  const list = course.things
  const out = []
  for (let i = firstAt(list, x); i < list.length && list[i].x < x + 90; i++) {
    const e = list[i]
    if (e.gone || e.name !== 'pidgeon') continue
    const at = enemyAt(e, scroll + JULIA_X)
    if (at.x > x && at.x < x + 82 && Math.abs(at.y - j.y) < 40) out.push(e)
  }
  return out
}

// O bico do espadarte, à frente da Julia, também apanha
function beakTouching(course, j, scroll, reach = 0) {
  const x = scroll + j.x
  const list = course.things
  const out = []
  for (let i = firstAt(list, x - 60); i < list.length && list[i].x < x + 260; i++) {
    const e = list[i]
    if (e.gone || e.type !== 'enemy') continue
    const at = enemyAt(e, scroll + JULIA_X)
    const box = ENEMIES[e.name].box
    if (x + 72 + reach > at.x + box[0] && x < at.x + box[2] && j.y + 24 > at.y + box[1] && j.y - 4 < at.y + box[3]) out.push(e)
  }
  return out
}

function stepFlight(course, j, x, v, steer, p) {
  const ground = course.highest(x - 12, x + 14 * v)
  if (ground !== null) p.floor = ground - 17 - CLEAR
  const pull = p.t < ARRIVE ? -0.6 : steer * 2.6
  j.vy += (pull - j.vy) * 0.14
  j.y += j.vy
  const floor = p.floor === undefined ? j.y : p.floor
  if (j.y > floor) { j.y = Math.max(floor, j.y - 3); j.vy = Math.min(0, j.vy) }
  if (j.y < 96) { j.y = Math.min(96, j.y + 3); j.vy = Math.max(0, j.vy) }
  if (p.left || !canLand(course, j, x, v)) return ''
  j.state = 'jump'
  j.vy = Math.max(-1, j.vy)
  return 'end'
}

// Só a largam onde vai cair em chão corrido, com tempo de ver o que vem
function canLand(course, j, x, v) {
  let y = j.y
  let vy = Math.max(-1, j.vy)
  for (let t = 1; t < 90; t++) {
    vy += GRAVITY
    y += vy
    const s = course.highest(x + t * v - 9, x + t * v + 14)
    if (course.legAt(x + t * v).sea) return true
    if (s !== null && y + 17 < s) continue
    return s !== null && calm(course, x + t * v - 44, x + (t + 40) * v)
  }
  return false
}

// Chão todo ao mesmo nível e sem obstáculos entre dois pontos
function calm(course, a, b) {
  const y = course.surface(a)
  if (y === null) return false
  b = Math.min(b, legEnd(course, a) - 1) // dali para a frente é a praia, e cair à água não faz mal
  for (let i = Math.floor(a / TILE); i <= Math.floor(b / TILE); i++) if (course.surface(i * TILE) !== y) return false
  return !course.things.some((t) => t.type === 'obstacle' && !t.gone && t.x > a - 12 && t.x < b)
}

const vineAt = (p, x) => {
  const i = clamp((x - p.from) / VINE_STEP, 0, p.path.length - 1)
  const a = Math.floor(i)
  return mix(p.path[a], p.path[Math.min(a + 1, p.path.length - 1)], i - a)
}
const vineEnd = (p) => p.from + (p.path.length - 1) * VINE_STEP

function stepVine(course, j, x, v, steer, p) {
  // Nos primeiros passos a ponta dispara para a frente
  const goal = x + TIP * smooth((p.t - 11) / 26)
  while (!p.done && vineEnd(p) < goal) grow(course, p, v, steer)
  j.y = vineAt(p, x) - 17
  j.vy = 0
  if (!p.done || x < vineEnd(p)) return ''
  j.ground = Math.abs(j.y + 17 - course.surface(x)) < 1
  if (!j.ground) j.state = 'jump'
  return 'end'
}

function grow(course, p, v, steer) {
  const at = vineEnd(p) + VINE_STEP
  if (at >= legEnd(course, p.from)) { p.done = true; return } // na praia acaba, e a Julia salta para a água
  const y = p.path[p.path.length - 1]
  // Sai do chão pela raiz, e só depois obedece a quem joga
  if (at - p.from <= p.lead) { p.path.push(y); return }
  if (p.rooted && at - p.from - p.lead <= ROOT[0]) { p.path.push(y - ROOT[1] * VINE_STEP / ROOT[0]); p.slope = -0.6; return }
  const under = course.highest(at - 14, at + 34)
  if (under !== null) p.under = under
  // Acabado o tempo desce para rente ao chão e pousa assim que houver chão corrido
  if (!p.left && !p.ending && under !== null && calm(course, at, at + 26 + (under - y) / 0.75 + 40 * v)) p.ending = true
  const low = p.ending ? course.surface(at) : (p.under === undefined ? y : p.under) - CLEAR
  let want = p.left ? steer * 0.75 : 0.75
  if (y > low) want = -0.95
  p.slope = mix(p.slope || 0, want, y > low ? 0.35 : 0.13)
  let next = y + p.slope * VINE_STEP
  if (next < 100) { next = Math.max(next, Math.min(y, 100)); p.slope *= 0.6 }
  if (y <= low && next >= low) { next = low; p.slope = 0; if (p.ending) p.done = true }
  p.path.push(next)
}

if (typeof module !== 'undefined') module.exports = { startPower, stepPower, worldPower, vineAt, vineEnd, legEnd, POWER_TIME, GRAPES_TO_WORLD_POWER, ARRIVE, SKEWER, FLOCK, VINE_STEP }
