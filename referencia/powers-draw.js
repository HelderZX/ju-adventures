// Os poderes no ecrã: bandos, espadarte e parreira. As regras estão em powers.js, os desenhos em tools/poderes.
'use strict'

const powersOn = 'poderes' in document.documentElement.dataset || new URLSearchParams(location.search).has('poderes')
const POWER_LABEL = { pidgeon: 'Pombos', skewer: 'Espetada', vine: 'Parreira' }
const JOIN_POINTS = 10
const CATCH_POINTS = [10, 20, 30]

// Pontos de encaixe, em pixels do quadro
const FLY = {
  center: [20, 26],
  // Costas, ombro e cachaço, em cada quadro: onde as patas de cada pombo agarram a camisola
  grips: [
    [[4, 17], [4, 17], [4, 16], [4, 16], [4, 15], [4, 15], [4, 16], [4, 16]],
    [[31, 15], [31, 14], [31, 14], [31, 15], [31, 15], [31, 16], [31, 16], [31, 15]],
    [[18, 2], [18, 3], [18, 3], [18, 4], [18, 4], [18, 3], [18, 3], [18, 2]],
  ],
  phase: [0, 3, 5], // as asas batem ao ritmo com que a camisola é puxada
  order: [1, 2, 0], // o do ombro fica por trás dela
}
const CLAWS = [30, 30, 30, 29, 29, 29, 29, 30].map((y) => [14, y])
const flyFrame = () => Math.floor(game.pw.t * 0.19) % 8
// O espadarte: a Julia está em center; o bico sai da cabeça neste ponto, com a altura de cada quadro
const RIDE = {
  center: [28, 22],
  swim: [36, 37, 37, 37, 36, 35, 35, 35].map((y) => [64, y]),
  stab: [[59, 36], [66, 36], [66, 36], [65, 35], [64, 35]],
  lunge: [-2, 6, 8, 5, 2],
}
const NOSE = 36 // comprimento do bico
// Onde voam os que se juntam depois dos três que a seguram
const ESCORT = [[42, -44], [56, -18], [-38, -48], [-54, -22]]

const powerReady = () => powersOn && game.power >= GRAPES_TO_WORLD_POWER && !game.j.bubble && !game.pw
  ? worldPower(game.course, game.j, game.scroll + game.j.x, game.v) : null

function useWorldPower() {
  const g = game
  // A parreira nasce do chão: a meio de um salto espera que a Julia pouse, menos se for a cair num buraco
  g.wait = powerReady() === 'vine' && !g.j.ground && g.j.y < GROUND - 8
  if (g.wait) return
  const x = g.scroll + g.j.x
  g.pw = startPower(g.course, g.j, g.scroll, g.v)
  g.power = 0
  g.angle = 0
  g.bursts.push({ f: 0 })
  if (g.pw.name === 'pidgeon') {
    for (let i = 0; i < g.pw.flock; i++) g.flock.push({ slot: i, x: -110 - i * 26, y: -70 - i * 14, f: i * 2.7, turn: -1 })
  }
  if (g.pw.name === 'vine') { g.vine = { p: g.pw, items: [], seen: 0, chunks: [], cut: 0, dive: 0, root: { x: x + g.pw.lead, y: g.j.y + 17, f: 0 } }; sounds.bounce() }
  sounds.full()
  vibrate([30, 30, 60])
}

function gain(n, x, y) {
  game.bonus += n
  game.plus.push({ n, x, y, t: 0 })
}

function endPower() {
  const g = game
  const { j, pw } = g
  g.safe = g.unseen = 60 // protegida sem piscar, para se ver bem a saída
  g.pw = null
  g.jumpFrame = 5
  if (pw.name === 'pidgeon') {
    for (const b of g.flock) Object.assign(b, { gone: 1, vx: 0.8 + Math.random() * 2.2, vy: -1.2 - Math.random() * 1.4 })
    feathers(g.scroll + j.x, j.y - 16, 5)
    sounds.pop()
  }
  if (pw.name === 'skewer') { g.mount = { x: 0, y: 0, vx: 1, fish: pw.skewer, wx: g.scroll + j.x, wy: j.y }; sounds.bubble(); j.vy = -4 }
}

function feathers(x, y, n) {
  for (let i = 0; i < n; i++) game.falls.push({ name: 'feather', x: x + (i - (n - 1) / 2) * 17 + Math.random() * 8, y: y - Math.random() * 26, f: Math.random() * 6, vy: 0.25 + Math.random() * 0.6, life: 90 })
}

// O que acontece quando a Julia toca em alguma coisa com um poder ligado
function powerTouch(t) {
  const g = game
  const { pw } = g
  if (pw.name === 'pidgeon' && t.type === 'obstacle') return // passa-lhe por cima
  const at = t.type === 'enemy' ? enemyAt(t, g.scroll + JULIA_X) : t
  if (pw.name === 'pidgeon' && t.name === 'pidgeon') {
    t.gone = true
    if (pw.flock < FLOCK) {
      g.flock.push({ slot: pw.flock++, x: at.x - g.scroll - g.j.x, y: at.y - g.j.y, f: Math.random() * 8, turn: 0 })
    } else feathers(at.x, at.y, 3)
    pw.left = Math.min(POWER_TIME, pw.left + 60)
    gain(JOIN_POINTS, at.x, at.y - 12)
    feathers(at.x, at.y, 2)
    sounds.alert()
    vibrate(20)
  } else if (pw.name === 'skewer' && t.type === 'enemy') {
    t.gone = true
    if (pw.skewer.length >= SKEWER) return smash(t)
    pw.stab = 1
    pw.skewer.push({ name: t.name, slide: 0, hit: 5 })
    g.freeze = 3
    gain(CATCH_POINTS[pw.skewer.length - 1], at.x, at.y - 14)
    burst(at.x, at.y, 8, SCRAPS[t.name], 2, 0.03)
    sounds.pop()
    vibrate(25)
    pw.left = pw.skewer.length === SKEWER ? 70 : Math.min(POWER_TIME, pw.left + 90)
    if (pw.skewer.length === SKEWER) sounds.record()
  } else smash(t)
}

function stepPowerArt() {
  const g = game
  const { j, pw } = g
  if (g.wait && powerReady()) useWorldPower()
  for (const b of g.bursts) b.f += 0.32
  g.bursts = g.bursts.filter((b) => b.f < 8)
  for (const p of g.plus) { p.t++; p.x += g.v * 0.75 }
  g.plus = g.plus.filter((p) => p.t < 50)
  for (const f of g.falls) {
    f.life--
    const floor = f.land ? g.course.surface(f.x) : null
    if (floor !== null && f.y > floor - 4 && f.y < floor + 6) continue
    f.f += 0.11; f.y += f.vy; f.x += Math.sin(f.f * 1.05) * 0.7
  }
  g.falls = g.falls.filter((f) => f.life > 0)

  for (const b of g.flock) {
    b.f += b.gone ? 0.42 : 0.3
    if (b.gone) { b.gone++; b.x += b.vx; b.y += b.vy; b.vy -= 0.02; continue }
    // Um pombo de frente trava longe da Julia, dá a volta e sobe por fora até ao seu lugar
    if (b.turn >= 0) { b.x -= g.v * 1.5 * (1 - b.turn / 6) ** 2; b.y -= 0.4; b.turn += 0.24; if (b.turn >= 6) b.turn = -1; continue }
    const [sx, sy] = flockSpot(b)
    const pull = b.slot < 3 ? 0.2 : 0.07
    b.x = mix(b.x, b.slot < 3 || Math.abs(b.y - sy) < 14 ? sx : Math.max(sx, 58), pull)
    b.y = mix(b.y, sy, pull)
  }
  g.flock = g.flock.filter((b) => !b.gone || b.gone < 90)
  if (pw && pw.name === 'pidgeon' && frame % 50 === 0) feathers(g.scroll + j.x - 10, j.y - 26, 1)

  if (pw && pw.name === 'skewer' && pw.stab < 0 && pw.skewer.length < SKEWER && beakTouching(g.course, j, g.scroll, 26).length) pw.stab = 0
  if (pw && pw.name === 'skewer') for (const s of pw.skewer) s.hit > 0 ? s.hit-- : s.slide = Math.min(1, s.slide + 0.09)
  if (g.mount) {
    const m = g.mount
    m.vx = Math.min(7, m.vx * 1.09)
    m.wx += g.v + m.vx
    m.wy += 0.6
    if (m.wx > g.scroll + viewW + 90) g.mount = null
  }
  if (g.vine) stepVineArt(g.vine)
}

// Lugar de um pombo em relação à Julia; as patas agarram-lhe a camisola
function flockSpot(b) {
  if (b.slot >= 3) {
    const [x, y] = ESCORT[b.slot - 3]
    return [x + Math.sin(frame / 19 + b.slot) * 3, y + Math.sin(frame / 13 + b.slot * 2) * 3]
  }
  const f = flyFrame()
  const grip = FLY.grips[b.slot][f]
  const claw = CLAWS[(f + FLY.phase[b.slot]) % 8]
  return [grip[0] - FLY.center[0] + 16 - claw[0], grip[1] - FLY.center[1] + 16 - claw[1]]
}

function drawBursts(x, y) {
  for (const b of game.bursts) draw('power_burst', b.f, x - 40 - b.f * 3, y - 40)
}

function drawFlock(x, y, back) {
  const g = game
  const depth = (b) => b.slot < 3 ? 10 + FLY.order.indexOf(b.slot) : b.slot
  for (const b of g.flock.filter((f) => (f.slot >= 3 || f.slot === 1) === back).sort((a, c) => depth(a) - depth(c))) {
    const held = b.slot < 3 && !b.gone && g.pw && g.pw.t > ARRIVE
    const f = held ? (flyFrame() + FLY.phase[b.slot]) % 8 : b.f % 8
    const [px, py] = held ? flockSpot(b) : [b.x, b.y]
    if (b.turn >= 0) draw('flock_turn', b.turn, x + b.x - 16, y + b.y - 16)
    else draw(b.slot < 3 && !b.gone ? 'flock' : 'flock_free', f, Math.round(x) + px - 16, Math.round(y) + py - 16)
  }
}

// ---------- Espadarte ----------

// Inclinado por colunas de 2 pixels, que não serrilha o bico como rodar o desenho
function tilted(name, f, x, y, lean) {
  const { w, h } = ATLAS[name]
  for (let c = 0; c < w; c += 2) part(name, c, 0, 2, h, x + c, y + tiltAt(c, lean), 2, h, f)
}
const tiltAt = (c, lean) => Math.round((c - RIDE.center[0]) * lean)

function drawSkewered(fish, dx, dy, [nx, ny], lean) {
  fish.forEach((s, i) => {
    if (s.hit > 0) return // ainda é o peixe inteiro, espalmado contra a ponta
    const at = nx + mix(NOSE, 6 + i * 11 + (s.name === 'fish1' && !i ? 2 : 0), smooth(s.slide))
    draw('skewer_' + s.name, (frame / 7 + i) % 2, dx + at - 12, dy + ny - 10 + tiltAt(at, lean) + i % 2)
  })
  const s = fish[fish.length - 1]
  if (!s || !(s.hit > 0)) return
  const at = nx + NOSE
  const { w, h } = ATLAS[s.name]
  const flat = s.hit > 2 ? 0.7 : 0.45
  ctx.drawImage(sheet, ...ATLAS[s.name].f[s.name === 'fish4' ? 1 : 0], w, h,
    Math.round(dx + at - 6), Math.round(dy + ny - h / 2 + tiltAt(at, lean)), Math.round(w * flat), h)
}

function drawRide(x, y) {
  const g = game
  const { pw } = g
  const dx = Math.round(x) - RIDE.center[0]
  const dy = Math.round(y) - RIDE.center[1]
  const lean = Math.round(g.angle / 5) * 5 * 0.008
  if (pw.t < ARRIVE) {
    tilted('mount', Math.floor(g.swim * 2 % 8), dx - (1 - smooth(pw.t / ARRIVE)) * 190, dy + (1 - pw.t / ARRIVE) * 10, 0)
    draw('player_swim', g.swim % 10, x - 17, y - 14)
    return
  }
  const climb = Math.floor((pw.t - ARRIVE) / 5)
  const stab = pw.stab >= 0
  const f = Math.floor(climb < 4 ? climb : stab ? pw.stab : 4 + (pw.t - ARRIVE - 20) * 0.17) % 8
  const push = climb >= 4 && stab ? RIDE.lunge[f] : 0
  tilted(climb < 4 ? 'ride_mount' : stab ? 'ride_stab' : 'ride', f, dx + push, dy, lean)
  drawSkewered(pw.skewer, dx + push, dy, (climb >= 4 && stab ? RIDE.stab : RIDE.swim)[f], lean)
}

function drawMountLeaving(left, cam) {
  const m = game.mount
  if (!m) return
  const x = m.wx - left - RIDE.center[0]
  const y = m.wy - cam - RIDE.center[1]
  const f = Math.floor(frame / 4 % 8)
  tilted('mount', f, x, y, 0.1)
  drawSkewered(m.fish, x, y, RIDE.swim[f], 0.1)
}

// ---------- Parreira ----------

// Sempre os mesmos enfeites no mesmo sítio da parreira
const scatter = (n) => Math.imul(n * 31 + 7, 0x9e3779b1) >>> 0

// A Julia já passou há DRY pixels: aqui a parreira está seca e parte-se. Começa a mudar de cor WILT pixels antes
const DRY = 62
const WILT = 30
const STEMS = [0, 0, 2, 2, 1, 3] // mais vezes os troços lisos do que os nós
const vineStart = (p) => p.from + p.lead + (p.rooted ? ROOT[0] : 0)

function stepVineArt(vine) {
  const g = game
  const { p } = vine
  const start = vineStart(p)
  const end = vineEnd(p)
  const x = g.scroll + g.j.x
  vine.root.f = Math.min(5, vine.root.f + 0.35)
  while (vine.seen * 15 + 14 < end - start) {
    const k = vine.seen++
    const h = scatter(k)
    if (k % 6 === 4) vine.items.push({ kind: 'grapes', at: start + k * 15 + 8, f: 0 })
    else vine.items.push({ kind: 'leaf', leaf: k % 3 === 2 ? 2 : h % 2, at: start + k * 15 + 4 + h % 8, f: 0 })
  }
  for (const o of vine.items) {
    const behind = x - o.at
    if (o.kind === 'grapes') {
      o.f = Math.min(6, o.f + 0.2)
      if (behind < 2 || g.pw !== p) continue
      o.gone = true
      g.grapes++
      g.pops.push({ x: o.at, y: vineAt(p, o.at) + 14, f: 0 })
      sounds.grape()
      continue
    }
    if (behind < DRY - WILT) o.f = Math.min(5, o.f + 0.17)
    else o.f = Math.min(7, Math.max(6, o.f + 0.12))
    if (behind > DRY - 4) {
      o.gone = true
      g.falls.push({ name: 'vine_fall', x: o.at, y: vineAt(p, o.at) + 2, f: 0, vy: 0.8, life: 60, land: true })
    }
  }
  vine.items = vine.items.filter((o) => !o.gone)

  // Os troços partem-se um a um, caem e desfazem-se no chão
  while (start + (vine.cut + 1) * 16 < Math.min(x - DRY, end)) {
    const at = start + vine.cut++ * 16 + 8
    vine.chunks.push({ x: at, y: vineAt(p, at) - 6, vy: 0, f: 0 })
  }
  for (const c of vine.chunks) {
    if (c.f >= 4) { c.f += 0.22; continue }
    c.vy += 0.2
    c.y += c.vy
    c.f = Math.min(3.9, c.f + 0.14)
    const floor = g.course.surface(c.x)
    if (floor !== null && c.y + 17 >= floor && c.y < floor) { c.y = floor - 16; c.f = 4 }
  }
  vine.chunks = vine.chunks.filter((c) => c.f < 8 && c.y < SEA + 60)
  if (p.done) vine.dive = Math.min(5, vine.dive + 0.3)
  if (end < x - 260) g.vine = null
}

function drawVine(left, cam) {
  const { vine } = game
  if (!vine) return
  const { p } = vine
  const x = game.scroll + game.j.x
  const start = vineStart(p)
  const end = vineEnd(p)
  const lands = p.done && !game.course.legAt(end + 1).sea
  const top = (wx) => Math.round(vineAt(p, wx)) - cam
  const item = (o) => {
    const sx = o.at - left
    if (o.kind === 'grapes') draw('vine_grapes', o.f, sx - 9, top(o.at) + 4)
    else draw('vine_leaf', o.leaf * 8 + Math.floor(o.f), sx - 11, top(o.at) + (o.leaf === 2 ? 3 : -18))
  }
  const hangs = (o) => o.kind === 'grapes' || o.leaf === 2
  for (const o of vine.items) if (!hangs(o)) item(o)
  const h = ATLAS.vine_stem.h
  for (let wx = Math.max(start + vine.cut * 16, Math.floor(left)); wx < end && wx < left + viewW; wx++) {
    const n = Math.floor((wx - start) / 16)
    const dry = x - wx > DRY - WILT + scatter(n) % 9 ? 4 : 0
    part('vine_stem', Math.floor(wx - start) % 16, 0, 1, h, wx - left, top(wx) - 3, 1, h, STEMS[scatter(n) % STEMS.length] + dry)
  }
  for (const c of vine.chunks) draw('vine_chunk', c.f, c.x - left - 11, c.y - cam)
  // A raiz recolhe-se na terra quando o caule parte
  const sunk = clamp(Math.floor((x - vine.root.x - DRY + 10) / 2), 0, 32)
  if (p.rooted && sunk < 32) part('vine_root', 0, 0, 48, 32 - sunk, vine.root.x - left - 24, vine.root.y - cam - 31 + sunk, 48, 32 - sunk, Math.floor(vine.root.f))
  for (const o of vine.items) if (hangs(o)) item(o)
  if (lands) draw('vine_dive', vine.dive, end - left - 17, top(end) - 33)
  else if (!p.rooted || (vine.root.f >= 4 && end > start)) draw('vine_tip', frame / 6 % 10, end - left, top(end) - 20)
}

// ---------- Por cima de tudo ----------

function drawPowerExtras(left, cam, x, y) {
  const g = game
  for (const f of g.falls) {
    const s = ATLAS[f.name]
    draw(f.name, f.f % 6, f.x - left - s.w / 2, f.y - cam - s.h / 2)
  }
  for (const p of g.plus) text('+' + p.n, p.x - left, p.y - cam - smooth(p.t / 20) * 12, 'gold', 0.5)
}

function drawPowerBar(x, y) {
  const g = game
  if (g.pw) {
    draw('scoreboard_bar', 0, x, y)
    draw('scoreboard_more', Math.max(1, Math.ceil(g.pw.left / POWER_TIME * 12)), x, y)
    return true
  }
  if (!powersOn || g.j.bubble || g.power <= GRAPES_TO_POWER) return false
  draw('scoreboard_bar', 12, x, y)
  if (g.power >= GRAPES_TO_WORLD_POWER) draw('scoreboard_more_full', (g.fullFrame += 0.16) % 13, x, y)
  else draw('scoreboard_more', (g.power - GRAPES_TO_POWER) / (GRAPES_TO_WORLD_POWER - GRAPES_TO_POWER) * 12, x, y)
  return true
}
