// Julia's Adventures na web: ecrãs, desenho, som e controlos. O percurso e as regras estão em
// course.js. Tudo se desenha primeiro numa folha de pixels do tamanho original (232 de altura) e só
// depois se amplia, para nunca haver pixels de tamanhos diferentes.
'use strict'

const VIEW_H = 232
const MIN_W = 412
const MAX_W = 560
const THEME = { desert: 0, florest: 1, ocean: 2 }
const WORLD_NAMES = { desert: 'Deserto', ocean: 'Oceano', florest: 'Floresta' }
const KINDS = { flat: 0, flatin: 1, flatend: 2, step: 3, stepend: 4, cliff: 5, cliffend: 6 }

const canvas = document.getElementById('game')
const screen_ = canvas.getContext('2d')
const page = document.createElement('canvas')
const ctx = page.getContext('2d')
const sheet = new Image()

let viewW = MIN_W
let viewH = VIEW_H
let zoom = 1 // pixels do ecrã por pixel do jogo
let below = 0 // terra a mais, em ecrãs altos
let safeL = 0
let safeR = 0
let inset = [0, 0]
let touchMode = matchMedia('(pointer: coarse)').matches
let upright = false

// ---------- Guardado ----------

const KEY = 'julias-adventures'
const save = { record: 0, sound: true, shake: true, runs: 0 }

function load() {
  try {
    const old = JSON.parse(localStorage.getItem(KEY))
    if (old) for (const k of Object.keys(save)) if (typeof old[k] === typeof save[k]) save[k] = old[k]
  } catch { /* sem armazenamento joga-se na mesma */ }
}

function store() {
  try { localStorage.setItem(KEY, JSON.stringify(save)) } catch { /* idem */ }
}

function vibrate(pattern) {
  if (save.shake && navigator.vibrate) try { navigator.vibrate(pattern) } catch { /* há browsers que recusam */ }
}

// ---------- Som ----------

let audio = null
let master = null

function wakeAudio() {
  if (!save.sound) return
  const Ctx = window.AudioContext || window.webkitAudioContext
  if (!audio && Ctx) {
    audio = new Ctx()
    master = audio.createGain()
    master.connect(audio.destination)
  }
  if (audio && audio.state === 'suspended') audio.resume()
}

function tone(from, to, time, type, volume, wait = 0) {
  if (!audio || !save.sound) return
  const at = audio.currentTime + wait
  const osc = audio.createOscillator()
  const gain = audio.createGain()
  osc.type = type
  osc.frequency.setValueAtTime(from, at)
  osc.frequency.exponentialRampToValueAtTime(to, at + time)
  gain.gain.setValueAtTime(volume, at)
  gain.gain.exponentialRampToValueAtTime(0.0001, at + time)
  osc.connect(gain).connect(master)
  osc.start(at)
  osc.stop(at + time)
}

const sounds = {
  jump: () => tone(300, 620, 0.12, 'triangle', 0.16),
  land: () => tone(150, 80, 0.06, 'triangle', 0.1),
  grape: () => { tone(880, 880, 0.06, 'square', 0.04); tone(1319, 1319, 0.14, 'square', 0.04, 0.06) },
  full: () => [659, 880, 1175, 1568].forEach((f, i) => tone(f, f, 0.12, 'triangle', 0.12, i * 0.06)),
  bubble: () => tone(240, 960, 0.3, 'sine', 0.2),
  pop: () => { tone(900, 180, 0.12, 'triangle', 0.2); tone(200, 90, 0.1, 'square', 0.05) },
  bounce: () => tone(180, 700, 0.22, 'sine', 0.2),
  splash: () => { for (let i = 0; i < 5; i++) tone(700 - i * 90, 160, 0.14, 'triangle', 0.09, i * 0.03) },
  alert: () => { tone(740, 740, 0.07, 'square', 0.04); tone(740, 740, 0.07, 'square', 0.04, 0.13) },
  hit: () => { tone(220, 45, 0.3, 'sawtooth', 0.18); tone(90, 40, 0.3, 'square', 0.12) },
  record: () => [523, 659, 784, 1047, 1319].forEach((f, i) => tone(f, f, 0.18, 'triangle', 0.12, i * 0.09)),
  tap: () => tone(440, 520, 0.05, 'triangle', 0.1),
  count: () => tone(520, 520, 0.06, 'triangle', 0.1),
}

// Música: uma volta de 32 tempos por mundo, em meios-tons a contar do lá; null é silêncio
const SONGS = {
  menu: { beat: 0.2, wave: 'triangle', lead: [12, null, 16, null, 19, null, 16, null, 21, null, 19, null, 16, null, 14, null, 12, null, 14, null, 16, null, 19, null, 16, null, 14, null, 12, null, null, null], bass: [0, 5, 9, 7] },
  desert: { beat: 0.16, wave: 'square', lead: [12, null, 13, 16, null, 13, 12, null, 17, null, 16, 13, null, 12, 10, null, 12, null, 13, 16, null, 17, 19, null, 17, 16, 13, null, 12, null, null, null], bass: [0, 1, 0, -2] },
  ocean: { beat: 0.24, wave: 'sine', lead: [19, null, null, 14, null, null, 17, null, 21, null, null, 17, null, null, 14, null, 19, null, null, 24, null, null, 21, null, 17, null, 19, null, 14, null, null, null], bass: [0, -4, -2, 3] },
  florest: { beat: 0.17, wave: 'triangle', lead: [12, 16, 19, null, 21, 19, 16, null, 14, 17, 21, null, 19, null, 16, null, 12, 16, 19, null, 24, 21, 19, null, 17, 16, 14, null, 12, null, null, null], bass: [0, 5, 3, 7] },
}
let song = null
let songStep = 0
let songAt = 0

function playMusic(name) {
  if (!audio || !save.sound || audio.state !== 'running') { song = null; return }
  if (!name) { song = null; return }
  if (song !== name) { song = name; songStep = 0; songAt = audio.currentTime + 0.05 }
  const s = SONGS[name]
  if (songAt < audio.currentTime) songAt = audio.currentTime + 0.05
  while (songAt < audio.currentTime + 0.25) {
    const wait = songAt - audio.currentTime
    const n = s.lead[songStep % 32]
    const pitch = (k) => 220 * 2 ** (k / 12)
    if (n !== null) tone(pitch(n), pitch(n), s.beat * 1.7, s.wave, s.wave === 'square' ? 0.018 : 0.045, wait)
    if (songStep % 4 === 0) tone(pitch(s.bass[(songStep >> 3) % 4] - 12), pitch(s.bass[(songStep >> 3) % 4] - 12), s.beat * 3, 'triangle', 0.07, wait)
    songStep++
    songAt += s.beat
  }
}

// ---------- Estado ----------

let room = 'home'
let frame = 0
let game = null
let homeScroll = 0
let fade = null // círculo que fecha e abre entre ecrãs
const keys = { up: false, down: false }
const fingers = new Map() // dedo -> 'up', 'down' ou nome de um botão

const askedSeed = new URLSearchParams(location.search).get('semente')

function newGame() {
  const seed = askedSeed ? +askedSeed : Math.floor(Math.random() * 1e9)
  room = 'game'
  game = {
    course: new Course(seed), seed, j: newJulia(), scroll: 0, v: 0, steps: 0,
    grapes: 0, power: 0, safe: 0, leaving: false, cam: landTop(), camV: 0, off: offset(),
    pw: null, bonus: 0, flock: [], falls: [], bursts: [], plus: [], mount: null, vine: null, wait: false, unseen: 0,
    bits: [], pops: [], splashes: [], bubbles: [], alerts: new Set(),
    run: 0, jumpFrame: 0, swim: 0, angle: 0, bubbleFrame: 0, fullFrame: 0,
    dead: 0, end: 0, shake: 0, freeze: 0, flash: 0, paused: false, resume: 0,
    world: '', banner: 0, hint: '', oldRecord: save.record, jump: false, drop: false, landed: 0,
  }
}

const points = () => Math.floor(game.scroll / 16) + game.grapes * 5 + game.bonus
const isOver = () => room === 'game' && game.dead > 0 && game.end >= 30
const landTop = () => -(viewH - VIEW_H - below)
// Chega a Julia mais para dentro, para o polegar esquerdo não a tapar
const offset = () => Math.min(74, Math.max(touchMode ? 34 : 0, viewW - MIN_W)) + safeL * 0.5

function goTo(next) { if (!fade) fade = { t: 0, next } }
function goHome() { room = 'home'; game = null }

function step() {
  frame++
  if (pending && --pending.left <= 0) {
    const { name } = pending
    pending = null
    if (BUTTONS[name].on() && !fade) BUTTONS[name].run()
  }
  if (fade && ++fade.t === 18) fade.next()
  if (fade && fade.t >= 36) fade = null
  if (room === 'home') homeScroll += 1.6
  else stepGame()
}

function stepGame() {
  const g = game
  if (upright) return
  if (g.paused) return
  if (g.resume > 0) {
    if (g.resume % 25 === 0) sounds.count()
    g.resume--
    return
  }
  if (g.freeze > 0) { g.freeze--; return }
  if (g.flash > 0) g.flash--
  if (g.shake > 0) g.shake -= 0.25
  if (g.banner > 0) g.banner--
  if (g.landed > 0) g.landed--
  stepBits()
  if (g.dead) return stepDead()
  if (fade && fade.t >= 18 && g.steps === 0 && fade.t < 26) return

  const { course, j } = g
  g.steps++
  course.extend(g.scroll + 1100)
  g.v = course.speed(g.scroll + JULIA_X)
  g.scroll += g.v
  g.off += (offset() - g.off) * 0.1

  const input = { up: held_('up'), down: held_('down'), jump: g.jump, drop: g.drop }
  g.jump = g.drop = false
  const bubbled = j.bubble > 0
  const before = j.state
  const what = g.pw ? stepPower(course, j, g.scroll, g.v, input, g.pw) : stepJulia(course, j, g.scroll, g.v, input, g.off)
  if (what === 'end') endPower()
  stepPowerArt()
  if (bubbled && !j.bubble) { g.safe = 45; sounds.pop(); burst(g.scroll + j.x, j.y, 18, ['#ffffff', '#c7cfdd', '#94fdff'], 2, 0.02) }
  if (g.safe > 0) g.safe--
  if (g.unseen > 0) g.unseen--

  const x = g.scroll + j.x
  if (what === 'jump') { sounds.jump(); g.jumpFrame = 0; dust(x, j.y + 17) }
  if (what === 'land') { sounds.land(); dust(x, j.y + 17); g.landed = 6 }
  if (what === 'bounce') { sounds.bounce(); g.jumpFrame = 0; vibrate(20) }
  if (what === 'splash' || what === 'leap') {
    sounds.splash()
    vibrate(25)
    g.jumpFrame = 0
    g.splashes.push({ x, f: 0 })
    burst(x, SEA - 6, 16, ['#ffffff', '#94fdff', '#4ef6ff'], 2.6, 0.12, -1.6)
  }
  if (before === 'jump' && !j.ground && what === '' && g.jumpFrame < 0) g.jumpFrame = 0

  // Animações, à cadência do original
  g.run += 0.2 * g.v / 2
  g.jumpFrame = Math.min(9, g.jumpFrame + 0.26)
  g.swim += 10 / 60
  g.bubbleFrame += 10 / 60
  const lean = j.state === 'swim' ? clamp(j.vy * 7, -20, 20) : j.state === 'lift' ? clamp(j.vy * 16, -42, 0) : 0
  g.angle += (lean - g.angle) * (j.state === 'swim' ? 0.12 : 0.2)
  if ((j.state === 'swim' || j.state === 'lift') && frame % (j.state === 'lift' ? 3 : 22) === 0) {
    g.bubbles.push({ x: x + 12, y: j.y - 4, big: frame % 5 === 0, t: Math.random() * 6 })
  }

  // Mundo novo
  const leg = course.legAt(x)
  if (leg.n !== g.world) {
    g.world = leg.n
    g.banner = 130
  }

  for (const t of touching(course, j, g.scroll)) {
    if (t.type === 'grape') takeGrape(t)
  }
  for (const t of touching(course, j, g.scroll, g.pw ? 16 : j.bubble ? 9 : 0)) {
    if (t.type === 'grape') continue
    if (g.pw) powerTouch(t)
    else if (j.bubble) smash(t)
    else if (!g.safe) { die(t.type === 'enemy' ? t.name : 'obstacle'); return }
  }
  if (g.pw && g.pw.name === 'pidgeon') for (const e of pigeonsNear(course, j, g.scroll)) powerTouch(e)
  if (g.pw && g.pw.name === 'skewer') for (const e of beakTouching(course, j, g.scroll)) powerTouch(e)
  if (j.dead) return die(j.dead)

  // Avisos de quem vem depressa
  const right = g.scroll - g.off + viewW
  for (const e of ahead(right)) {
    if (!g.alerts.has(e)) { g.alerts.add(e); sounds.alert() }
  }
  moveCamera()
}

// Pombos e espadartes que ainda não se veem mas estão a chegar
function ahead(right) {
  const g = game
  const list = g.course.things
  const out = []
  for (let i = firstAt(list, g.scroll); i < list.length && list[i].x < g.scroll + 760; i++) {
    const e = list[i]
    if (e.type !== 'enemy' || e.gone || (e.name !== 'pidgeon' && e.name !== 'fish1')) continue
    const at = enemyAt(e, g.scroll + JULIA_X)
    const wait = (at.x - 16 - right) / (g.v * (1 + ENEMIES[e.name].ratio))
    if (wait > 0 && wait < 50) out.push(e)
  }
  return out
}

// A câmara acompanha a Julia ao mergulhar e ao subir, com arranque e travagem suaves
function moveCamera() {
  const g = game
  const sea = g.course.legAt(g.scroll + g.j.x).sea
  if (g.j.state === 'lift') g.leaving = true
  else if (!sea) g.leaving = false
  // Só começa a descer quando a Julia já vai a cair para a água, e não volta atrás
  const wet = sea && !g.leaving && (g.j.state === 'swim' || (!g.j.coyote && !g.j.ground && g.j.vy >= 0 && g.j.y > GROUND - 30))
  let goal = wet ? SEA : landTop()
  // Ao sair da água sobe com a Julia, para já se ver a margem quando ela salta
  if (g.j.state === 'lift') {
    const l = g.j.lift
    goal = Math.min(g.cam, mix(SEA, landTop(), smooth((g.scroll + g.j.x - l.x) / (l.to - l.x) * 1.12)))
    goal = Math.max(goal, g.j.y + 34 - viewH)
    g.camV = goal - g.cam
    g.cam = goal
    return
  }
  const want = clamp((goal - g.cam) * 0.1, -6.5, 6.5)
  g.camV += (want - g.camV) * 0.16
  g.cam += g.camV
  if (Math.abs(goal - g.cam) < 0.4 && Math.abs(g.camV) < 0.2) { g.cam = goal; g.camV = 0 }
  g.cam = clamp(g.cam, landTop(), SEA)
  // Nunca sai do ecrã
  if (g.j.y + 22 > g.cam + viewH) g.cam = Math.min(SEA, g.j.y + 22 - viewH)
  if (g.j.y - 18 < g.cam && g.cam > landTop()) g.cam = Math.max(landTop(), g.j.y - 18)
}

function takeGrape(t) {
  const g = game
  t.gone = true
  g.grapes++
  g.pops.push({ x: t.x, y: t.y, f: 0 })
  // Com a bolha à volta as uvas dão pontos, mas a barra só volta a encher depois
  const most = powersOn ? GRAPES_TO_WORLD_POWER : GRAPES_TO_POWER
  if (!g.j.bubble && !g.pw && g.power < most && ++g.power % GRAPES_TO_POWER === 0) { sounds.full(); vibrate(30) } else sounds.grape()
}

const SCRAPS = {
  desert: ['#33984b', '#5ac54f', '#1e6f50'], florest: ['#8a4836', '#5d2c28', '#b4b4b4'], ocean: ['#db3ffd', '#ffa214', '#33984b'],
  pidgeon: ['#5d5d5d', '#858585', '#b4b4b4'], fish1: ['#e07438', '#ffa214', '#c64524'], fish2: ['#db3ffd', '#93388f', '#ffffff'],
  fish3: ['#8a4836', '#bf6f4a', '#5d2c28'], fish4: ['#33984b', '#5ac54f', '#ffffff'],
}

function smash(t) {
  t.gone = true
  const at = t.type === 'enemy' ? enemyAt(t, game.scroll + JULIA_X) : { x: t.x, y: t.y - 8 }
  burst(at.x, at.y, 14, SCRAPS[t.name || t.world], 2.4, 0.09, -1)
  sounds.pop()
  vibrate(15)
}

function usePower() {
  const g = game
  if (room !== 'game' || g.dead || g.paused || g.resume || !canBubble()) return
  if (powerReady()) return useWorldPower()
  g.power -= GRAPES_TO_POWER
  g.j.bubble = BUBBLE_TIME
  g.bubbleFrame = 0
  sounds.bubble()
  vibrate(30)
}

function die(why) {
  const g = game
  const { j } = g
  g.dead = 1
  g.why = why
  g.freeze = 5
  g.flash = 6
  g.shake = 5
  j.wet = j.state === 'swim' || j.state === 'lift'
  j.vy = why === 'hole' ? 0 : j.wet ? -1.5 : -4.2
  g.points = points()
  save.runs++
  if (g.points > save.record) save.record = g.points
  store()
  burst(g.scroll + j.x, j.y, 12, ['#db3ffd', '#ffffff', '#b335cc'], 2.2, 0.05, -0.5)
  sounds.hit()
  vibrate([60, 40, 90])
}

function stepDead() {
  const g = game
  const { j } = g
  g.dead++
  g.v *= 0.92
  g.scroll += g.v
  j.vy += j.wet ? 0.03 : 0.22
  j.y += j.vy
  g.angle += j.wet ? 2 : 6
  if (g.dead < 45) return
  g.end++
  if (g.end > 30 && g.end < 75 && g.end % 5 === 0 && g.points) sounds.tap()
  if (g.end === 80 && g.points > g.oldRecord) { sounds.record(); vibrate([30, 40, 30, 40, 60]) }
}

function setPause(on) {
  const g = game
  if (room !== 'game' || g.dead || on === g.paused) return
  g.paused = on
  keys.up = keys.down = false
  g.jump = g.drop = false
  if (!on) g.resume = 75
  else g.resume = 0
}

// ---------- Pontinhos ----------

function burst(x, y, n, colors, speed, grv, up = 0) {
  for (let i = 0; i < n; i++) {
    const a = (i + Math.random()) / n * Math.PI * 2
    const v = speed * (0.4 + Math.random() * 0.6)
    game.bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v + up, grv, life: 20 + Math.random() * 18, color: colors[i % colors.length], size: i % 3 ? 2 : 1 })
  }
}

function dust(x, y) {
  const world = game.course.legAt(x).world
  const colors = world === 'florest' ? ['#5ac54f', '#33984b'] : ['#fac67d', '#edab50']
  for (let i = 0; i < 5; i++) game.bits.push({ x: x - 6 + Math.random() * 8, y: y - 1, vx: -0.3 - Math.random(), vy: -Math.random() * 0.8, grv: 0.05, life: 10 + Math.random() * 8, color: colors[i % 2], size: 2 })
}

function stepBits() {
  const g = game
  for (const b of g.bits) { b.x += b.vx; b.y += b.vy; b.vy += b.grv; b.vx *= 0.97; b.life-- }
  g.bits = g.bits.filter((b) => b.life > 0)
  for (const p of g.pops) p.f += 0.5
  g.pops = g.pops.filter((p) => p.f < 16)
  for (const s of g.splashes) s.f += 0.22
  g.splashes = g.splashes.filter((s) => s.f < 6)
  for (const b of g.bubbles) { b.y -= 0.7; b.t += 0.12; b.x += Math.sin(b.t) * 0.3 }
  g.bubbles = g.bubbles.filter((b) => b.y > SEA + 2 && b.x > g.scroll - 200)
}

// ---------- Desenho ----------

function draw(name, i, x, y) {
  const s = ATLAS[name]
  const [sx, sy] = s.f[Math.max(0, Math.min(s.f.length - 1, Math.floor(i)))]
  ctx.drawImage(sheet, sx, sy, s.w, s.h, Math.round(x), Math.round(y), s.w, s.h)
}

function part(name, sx, sy, w, h, x, y, dw = w, dh = h, i = 0) {
  const s = ATLAS[name]
  ctx.drawImage(sheet, s.f[i][0] + sx, s.f[i][1] + sy, w, h, Math.round(x), Math.round(y), dw, dh)
}

function rect(x, y, w, h, color) {
  ctx.fillStyle = color
  ctx.fillRect(Math.round(x), Math.round(y), w, h)
}

function textWidth(s, big) {
  let w = 0
  for (const c of s) w += c === ' ' ? 4 : LETTERS[c][1] + 1
  return (w - 1) * (big ? 2 : 1)
}

// y é o topo das maiúsculas; align: 0 à esquerda, 0.5 ao centro, 1 à direita
function text(s, x, y, font = 'white', align = 0) {
  s = String(s)
  const big = font === 'big'
  const k = big ? 2 : 1
  x = Math.round(x - textWidth(s, big) * align)
  for (const c of s) {
    if (c === ' ') { x += 4 * k; continue }
    draw('font_' + font, LETTERS[c][0], x - 1, y - 1 - 2 * k)
    x += (LETTERS[c][1] + 1) * k
  }
}

// Repete uma camada na horizontal
function strip(name, scroll, y, i = 0) {
  const w = ATLAS[name].w
  for (let x = -(Math.floor(scroll) % w); x < viewW; x += w) draw(name, i, x, y)
}

function sky(world, scroll, top, cam) {
  // As camadas de trás descem mais devagar do que o chão quando a câmara mergulha
  const y = (slow) => Math.round(-(cam - top) * slow) - top
  if (world === 'desert') {
    rect(0, 0, viewW, viewH, '#378688')
    strip('bg2_back', scroll * 0.03, y(0.5))
    strip('bg2_cover', scroll * 0.06 + frame * 0.05, y(0.5) + top)
    strip('bg2_1', scroll * 0.1, y(0.65))
    strip('bg2', scroll * 0.2, y(0.8))
  } else {
    rect(0, 0, viewW, viewH, '#29544d')
    strip('forest_back', scroll * 0.03, y(0.5))
    strip('forest_far', scroll * 0.1, y(0.6))
    // Os troncos continuam para cima em ecrãs altos
    const m = y(0.72)
    const w = ATLAS.forest_mid.w
    if (m > 0) for (let x = -(Math.floor(scroll * 0.22) % w); x < viewW; x += w) part('forest_mid', 0, 0, w, 1, x, 0, w, m)
    strip('forest_mid', scroll * 0.22, m)
    strip('forest_rays', scroll * 0.05, y(0.5))
    strip('forest_near', scroll * 0.4, y(0.85))
    strip('forest_cover', scroll * 0.32, y(0.6) + top)
  }
}

function sea(scroll, y) {
  // A cor de cima continua um pouco, para não se ver nada entre a onda e o fundo quando ela balança
  rect(0, y - 4, viewW, 4, '#14effe')
  if (y >= viewH) return
  ctx.beginPath()
  ctx.rect(0, y, viewW, viewH)
  ctx.clip()
  strip('bg3_back', scroll * 0.03, y)
  const over = viewH - y - VIEW_H
  draw('bg3_shine1', (frame / 6) % 20, viewW - 330, y)
  strip('bg3_1', scroll * 0.12, y)
  strip('bg3', scroll * 0.28, y)
  if (over > 0) rect(0, y + VIEW_H, viewW, over, '#00396d')
  const up = Math.floor(frame * 0.35) % VIEW_H
  strip('bg3_bubbles', scroll * 0.6, y - up)
  strip('bg3_bubbles', scroll * 0.6, y - up + VIEW_H)
}

function ground(course, left, cam) {
  for (let i = Math.floor(left / TILE); i * TILE < left + viewW; i++) {
    const p = course.piece(i)
    const x = i * TILE - Math.floor(left)
    if (!p) { pit(course, i, x, cam); continue }
    const base = (p.world === 'ocean' ? SEA : 0) - Math.floor(cam)
    const h = ATLAS.ground_desert_l.h
    for (const [side, dx] of [['left', 0], ['right', 16]]) {
      const [kind, stain] = p[side]
      const s = side[0]
      const y = base + VIEW_H - h
      if (y < viewH && y + h > 0) draw(`ground_${p.world}_${s}`, p.level * 7 + KINDS[kind + stain], x + dx, y)
      // Só num buraco pequeno ou ao pé da água há parede à vista mais abaixo
      const wall = kind === 'cliff' ? 1 : 0
      for (let d = base + VIEW_H; d < viewH; d += 64) if (d > -64) draw(`deep_${p.world}_${s}`, wall, x + dx, d)
    }
    // Pedras, ossos e raízes enterrados, sempre nos mesmos sítios
    if (p.world !== 'ocean' && base + VIEW_H < viewH && p.left[0] !== 'cliff' && p.right[0] !== 'cliff') {
      for (let k = 0; k < 10; k++) {
        const h2 = Math.imul(i * 31 + k * 17 + 7, 0x9e3779b1) >>> 0
        if (h2 % 100 < 34) draw(`buried_${p.world}${(h2 >>> 8) % 4}`, 0, x + 2 + (h2 >>> 12) % 14, base + VIEW_H + 6 + k * 24 + (h2 >>> 18) % 8)
      }
    }
  }
}

// O fundo escuro de um buraco
function pit(course, i, x, cam) {
  let a = i
  let b = i
  while (course.level(a - 1) === null) a--
  while (course.level(b + 1) === null) b++
  const low = Math.min(course.level(a - 1), course.level(b + 1))
  const world = course.legAt(i * TILE).world
  const [edge, c1, c2, c3] = world === 'desert' ? ['#5d2c28', '#4c2625', '#391f21', '#2a1719'] : ['#134c4c', '#391f21', '#2a1719', '#1f1113']
  const y = GROUND - STEP * low - Math.floor(cam)
  for (let k = 0; k < TILE; k += 2) {
    const jag = [2, 0, 1, 3, 1, 0, 2, 1, 0, 3, 1, 2, 0, 1, 2, 1][k / 2]
    rect(x + k, y + jag, 2, 2, '#131313')
    rect(x + k, y + jag + 2, 2, 4, edge)
    rect(x + k, y + jag + 6, 2, 7, c1)
    rect(x + k, y + jag + 12, 2, 8, c2)
    rect(x + k, y + jag + 18, 2, viewH, c3)
  }
}

function fish(e, x, y) {
  const s = ATLAS[e.name]
  const art = ENEMIES[e.name].art
  if (e.name === 'fish4') {
    // Incha quando a Julia se aproxima
    const near = Math.abs(x - (game.off + game.j.x)) < 120
    return draw('fish4', near ? 1 : 0, x + art[0], y + art[1])
  }
  // O corpo ondula da cabeça para a cauda, em fatias de um pixel de altura
  for (let c = 0; c < s.w; c += 4) {
    const k = Math.max(0, c / s.w - 0.3)
    part(e.name, c, 0, Math.min(4, s.w - c), s.h, x + art[0] + c, y + art[1] + Math.round(Math.sin(frame / 7 - c / 9) * 3 * k))
  }
}

function things(course, left, cam, kind) {
  const list = course.things
  const lx = Math.floor(left)
  const ly = Math.floor(cam)
  const reach = kind === 'enemy' ? 420 : 40
  for (let i = firstAt(list, left - 300); i < list.length && list[i].x < left + viewW + 40; i++) {
    const t = list[i]
    if (t.gone || t.type !== kind) continue
    if (t.x < left - reach) continue
    if (kind === 'decor') draw(`decor_${t.world}${t.kind}`, 0, t.x - lx - 3, t.y - ly - 5)
    else if (kind === 'obstacle') draw(`obstacle_${t.world}${t.kind + 1}`, 0, t.x - lx - 16, t.y - ly + 3 - 26)
    else if (kind === 'grape') draw('grape', 0, t.x - lx - 8, t.y - ly - 8 + Math.round(Math.sin(frame / 16 + t.x) * 2))
    else {
      const at = enemyAt(t, game.scroll + JULIA_X)
      const x = at.x - lx
      const y = at.y - ly
      if (x < -60 || x > viewW + 60) continue
      if (t.name === 'pidgeon') draw('pidgeon', (frame / 3) % 10, x - 13, y - 9)
      else fish(t, x, y)
    }
  }
}

function julia(x, y) {
  const g = game
  const { j } = g
  if (g.pw && g.pw.name === 'skewer') return drawRide(x, y)
  if (g.safe && !g.unseen && !g.dead && frame % 8 < 4) return
  ctx.save()
  ctx.translate(Math.round(x), Math.round(y))
  const wet = j.state === 'swim' || j.state === 'lift'
  if (g.dead) {
    ctx.rotate(g.angle * Math.PI / 180)
    draw(j.wet ? 'player_swim' : 'player_jump', j.wet ? 2 : 5, j.wet ? -17 : -16, j.wet ? -14 : -16)
  } else if (wet) {
    if (Math.abs(g.angle) > 4) ctx.rotate(Math.round(g.angle / 5) * 5 * Math.PI / 180)
    draw('player_swim', g.swim % 10, -17, -14)
  } else if (j.state === 'fly' && g.pw.t > ARRIVE) draw('player_fly', flyFrame(), -FLY.center[0], -FLY.center[1])
  else if (j.state === 'run') draw('player_run', g.run % 8, -16, -16)
  else draw('player_jump', g.jumpFrame, -16, -16)
  ctx.restore()
}

function bubble(x, y, back) {
  const g = game
  const left = g.j.bubble
  if (!left || g.dead) return
  const f = g.bubbleFrame % 7
  // Nos últimos segundos pisca, cada vez mais depressa
  const show = left > 150 || frame % (left > 60 ? 16 : 8) < (left > 60 ? 10 : 4)
  if (!show) return
  if (back) {
    ctx.globalAlpha = 0.6
    draw('bubble_colors', f, x - 22, y - 22)
    ctx.globalAlpha = 1
    return
  }
  draw('bubble', f, x - 22, y - 22)
  draw('bubble_bright', f, x - 22, y - 22)
}

// De que lado de água se está: que mundo de terra se vê por cima
function landWorld(course, x) {
  const leg = course.legAt(x)
  if (!leg.sea) return leg.world
  const middle = (leg.from + leg.to) / 2 * TILE
  return WORLDS[(leg.n + (x < middle ? -1 : 1) + WORLDS.length) % WORLDS.length]
}

// Onde há mar no ecrã, em pixels do ecrã
function waters(course, left) {
  const out = []
  for (let n = course.legAt(left).n; n < course.legs.length; n++) {
    const leg = course.legs[n]
    if (leg.from * TILE > left + viewW) break
    if (leg.sea) out.push([Math.max(0, leg.from * TILE - Math.floor(left)), Math.min(viewW, leg.to * TILE - Math.floor(left))])
  }
  return out
}

function clip(a, b, make) {
  if (b <= a) return
  ctx.save()
  ctx.beginPath()
  ctx.rect(a, 0, b - a, viewH)
  ctx.clip()
  make()
  ctx.restore()
}

function drawGame() {
  const g = game
  const { course, j } = g
  const off = g.off
  const left = g.scroll - off
  const cam = Math.round(g.cam)
  ctx.save()
  if (g.shake > 0) ctx.translate(Math.round((Math.random() - 0.5) * g.shake), Math.round((Math.random() - 0.5) * g.shake))
  const seas = waters(course, left)
  const seaY = SEA - cam
  if (seaY > 0) sky(landWorld(course, g.scroll + JULIA_X), g.scroll + 500, landTop(), cam)
  for (const [a, b] of seas) {
    clip(a - 4, b + 4, () => {
      if (seaY > -20) water(left, seaY, 1)
      sea(g.scroll, seaY)
    })
  }
  ground(course, left, cam)
  // Só o cenário fica azulado: a Julia, os obstáculos e os peixes veem-se com as cores deles
  for (const [a, b] of seas) if (seaY < viewH) rect(a, Math.max(0, seaY), b - a, viewH, 'rgba(0, 205, 249, .16)')
  things(course, left, cam, 'decor')
  things(course, left, cam, 'obstacle')
  things(course, left, cam, 'grape')
  for (const b of g.bubbles) if (b.y > SEA) ring(b.x - left, b.y - cam, b.big)
  things(course, left, cam, 'enemy')
  const x = off + j.x
  const y = j.y - cam
  drawVine(left, cam)
  drawMountLeaving(left, cam)
  drawBursts(x, y)
  drawFlock(x, y, true)
  bubble(x, y, true)
  julia(x, y)
  drawFlock(x, y, false)
  bubble(x, y, false)
  if (seaY > -20 && seaY < viewH + 20) {
    ctx.globalAlpha = 0.6
    for (const [a, b] of seas) clip(a, b, () => water(left, seaY, 0))
    ctx.globalAlpha = 1
  }
  for (const s of g.splashes) draw('splash', s.f, s.x - left - 24, seaY - 45)
  for (const p of g.pops) draw('grapeDestroy', p.f, p.x - left - 24, p.y - cam - 24)
  drawPowerExtras(left, cam, x, y)
  for (const b of g.bits) rect(b.x - left, b.y - cam, b.size, b.size, b.color)
  ctx.restore()
  if (g.flash) rect(0, 0, viewW, viewH, `rgba(255, 255, 255, ${g.flash / 12})`)

  drawAlerts(left, cam)
  if (g.end) return drawEnd()
  hud()
  if (g.banner > 0 && !g.paused) {
    const leg = course.legs[g.world]
    const t = 130 - g.banner
    const drop = t < 14 ? (1 - smooth(t / 14)) * -40 : g.banner < 14 ? (1 - smooth(g.banner / 14)) * -40 : 0
    text(WORLD_NAMES[leg.world], viewW / 2, 14 + drop, 'big', 0.5)
  }
  hints()
  if (g.paused) return drawPause()
  if (g.resume) text(Math.ceil(g.resume / 25), viewW / 2, viewH / 2 - 30, 'big', 0.5)
  if (touchMode) drawTouch()
}

function ring(x, y, big) {
  const c = '#c7cfdd'
  if (!big) return rect(x, y, 2, 2, c)
  rect(x + 1, y, 2, 1, c); rect(x + 1, y + 3, 2, 1, c); rect(x, y + 1, 1, 2, c); rect(x + 3, y + 1, 1, 2, '#ffffff')
}

// A superfície: a onda original, a balançar
function water(left, seaY, back) {
  const drift = Math.floor(left + frame * (back ? 0.15 : -0.2) + (back ? 13 : 0))
  const y = seaY - 64 + Math.round(Math.sin(frame / 28 + back * 2)) - back * 2
  for (let x = -(((drift % 32) + 32) % 32); x < viewW; x += 32) draw('water', 0, x, y)
}

function drawAlerts(left, cam) {
  const g = game
  if (g.dead || g.paused) return
  for (const e of ahead(left + viewW)) {
    const at = enemyAt(e, g.scroll + JULIA_X)
    let x = viewW - safeR - 28
    const y = clamp(at.y - cam - 10, 40, viewH - 40)
    if (touchMode && y > viewH - 145) x -= 60
    draw('alert', (frame / 9) % 2, x, y)
  }
}

function hud() {
  const g = game
  const x = 6 + safeL
  const y = 6
  const world = g.course.legs[g.world || 0].world
  draw('hud', THEME[world], x, y)
  const bubble = g.j.bubble
  if (drawPowerBar(x, y)) { /* a segunda volta da barra */ } else if (bubble) draw('scoreboard_bar', Math.ceil(bubble / BUBBLE_TIME * 12), x, y)
  else if (g.power >= GRAPES_TO_POWER) draw('scoreboard_bar_full', (g.fullFrame += 0.12) % 13, x, y)
  else draw('scoreboard_bar', g.power / GRAPES_TO_POWER * 12, x, y)
  text(points(), x + 36, y + 12)
  text(g.grapes, x + 36, y + 40)
  button('pause')
}

// As teclas, só a quem está ao teclado, nas primeiras partidas e quando fazem falta
function hints() {
  const g = game
  if (touchMode || g.paused || g.resume) return
  const y = viewH - 16
  if (g.power >= GRAPES_TO_POWER && !g.j.bubble && save.runs < 6) return text('E  ' + (POWER_LABEL[powerReady()] || 'Bolha'), 90 + safeL, 34, 'gold')
  if (g.pw && g.pw.t < 200 && save.runs < 6) return text('Espaço  Subir     Seta para baixo  Descer', viewW / 2, y, 'white', 0.5)
  if (save.runs > 2) return
  if (g.world === 0 && g.steps < 260) text('Espaço  Saltar     Seta para baixo  Descer', viewW / 2, y, 'white', 0.5)
  if (g.world === 1 && g.banner) text('Espaço  Subir     Seta para baixo  Descer', viewW / 2, y, 'white', 0.5)
}

// ---------- Botões ----------

const TOUCH = {
  up: { at: () => [viewW - safeR - 64, viewH - 62] },
  down: { at: () => [safeL + 8, viewH - 62] },
  bubble: { at: () => [viewW - safeR - 64, viewH - 124] },
}

const canBubble = () => game.power >= GRAPES_TO_POWER && !game.j.bubble && !game.pw

function drawTouch() {
  if (game.dead) return
  draw('touch_down', held_('down') ? 1 : 0, ...TOUCH.down.at())
  draw('touch_up', held_('up') ? 1 : 0, ...TOUCH.up.at())
  if (canBubble()) {
    const [x, y] = TOUCH.bubble.at()
    draw('touch_' + (powerReady() || 'bubble'), held_('bubble') ? 1 : 0, x, y)
  }
}

const held_ = (name) => keys[name] || [...fingers.values()].includes(name)

const mid = (w) => Math.round((viewW - w) / 2)
const panelY = () => Math.round((viewH - 136) / 2) + 6
const inPause = () => room === 'game' && game.paused

// Onde está cada botão, quando aparece, que desenho usa e o que faz
const BUTTONS = {
  play: { on: () => room === 'home', at: () => [mid(80), homeY() + 160], art: () => 'small', label: 'Jogar', run: () => goTo(newGame) },
  sound: { on: () => room === 'home', at: () => [viewW - safeR - 36, 8], art: () => save.sound ? 'sound' : 'mute', run: toggleSound },
  shake: { on: () => room === 'home' && touchMode, at: () => [viewW - safeR - 36, 40], art: () => save.shake ? 'shake' : 'still', run: toggleShake },
  pause: { on: () => room === 'game' && !game.dead && !game.paused && !game.resume, at: () => [viewW - safeR - 36, 8], art: () => 'pause', run: () => setPause(true) },
  resume: { on: inPause, at: () => [mid(112), panelY() + 46], art: () => 'wide', label: 'Continuar', run: () => setPause(false) },
  restart: { on: inPause, at: () => [mid(190) + 4, panelY() + 92], art: () => 'again', run: () => goTo(newGame) },
  sound2: { on: inPause, at: () => [mid(190) + 54, panelY() + 92], art: () => save.sound ? 'sound' : 'mute', run: toggleSound },
  shake2: { on: inPause, at: () => [mid(190) + 106, panelY() + 92], art: () => save.shake ? 'shake' : 'still', run: toggleShake },
  leave: { on: inPause, at: () => [mid(190) + 156, panelY() + 92], art: () => 'home', run: () => goTo(goHome) },
  again: { on: isOver, at: () => [mid(210) + 18, panelY() + 98], art: () => 'wide', label: 'Jogar outra vez', run: () => goTo(newGame) },
  home: { on: isOver, at: () => [mid(210) + 160, panelY() + 98], art: () => 'home', run: () => goTo(goHome) },
}

let pending = null

function button(name, dy = 0) {
  const b = BUTTONS[name]
  const [x, y] = b.at()
  const down = (pending && pending.name === name) || [...fingers.values()].includes(name)
  const art = 'button_' + b.art()
  draw(art, down ? 1 : 0, x, y + dy)
  if (b.label) text(b.label, x + ATLAS[art].w / 2, y + 10 + dy + (down ? 1 : 0), 'white', 0.5)
}

function buttonAt(x, y) {
  return Object.keys(BUTTONS).find((name) => {
    if (!BUTTONS[name].on()) return false
    const [bx, by] = BUTTONS[name].at()
    const s = ATLAS['button_' + BUTTONS[name].art()]
    return x > bx - 6 && x < bx + s.w + 6 && y > by - 5 && y < by + s.h + 5
  })
}

function toggleSound() {
  save.sound = !save.sound
  store()
  if (save.sound) { wakeAudio(); sounds.tap() } else if (audio) audio.suspend()
}

function toggleShake() {
  save.shake = !save.shake
  store()
  vibrate(40)
}

// ---------- Ecrãs ----------

const homeY = () => Math.max(0, Math.round((viewH - VIEW_H) * 0.5))

function drawHome() {
  const extra = viewH - VIEW_H
  rect(0, 0, viewW, extra, '#1f2f55')
  strip('menu_sky', homeScroll * 0.06, extra)
  // Areia a passar por baixo dos pés da Julia
  const x0 = Math.floor(homeScroll)
  for (let i = Math.floor(x0 / TILE); i * TILE < x0 + viewW; i++) {
    const on = (k) => ((k * 7) % 10) < 4
    const l = on(i) ? (on(i - 1) ? 1 : 2) : 0
    const r = on(i) ? (on(i + 1) ? 1 : 2) : 0
    draw('ground_desert_l', l, i * TILE - x0, viewH - ATLAS.ground_desert_l.h)
    draw('ground_desert_r', r, i * TILE + 16 - x0, viewH - ATLAS.ground_desert_l.h)
  }
  draw('player_run', (frame * 0.17) % 8, safeL + 62 - 16, extra + GROUND - 17 - 16)
  draw('logo', 0, mid(306), homeY() + 3 + Math.round(Math.sin(frame / 40) * 2))
  button('play')
  button('sound')
  if (touchMode) button('shake')
  if (save.record) text('Recorde ' + save.record, viewW - safeR - 14, viewH - 17, 'gold', 1)
}

function drawPause() {
  rect(0, 0, viewW, viewH, 'rgba(12, 20, 34, .55)')
  const x = mid(210)
  const y = panelY()
  draw('panel', 0, x, y)
  text('Pausa', viewW / 2, y + 18, 'big', 0.5)
  for (const n of ['resume', 'restart', 'sound2', 'shake2', 'leave']) button(n)
}

function drawEnd() {
  const g = game
  const k = Math.min(1, g.end / 30) - 1
  const drop = Math.round((2.4 * k * k * k + 1.4 * k * k) * 260)
  rect(0, 0, viewW, viewH, `rgba(12, 20, 34, ${Math.min(0.5, g.end / 40)})`)
  const x = mid(210)
  const y = panelY() + drop
  draw('panel', 0, x, y)
  // Sentada em cima do quadro, como no logótipo
  draw('player_jump', 5, x + 158, y - 24)
  const count = Math.round(g.points * clamp((g.end - 30) / 45, 0, 1))
  const best = g.points > g.oldRecord
  const shown = best && g.end > 78
  text(shown ? 'Novo recorde!' : 'Fim da corrida', viewW / 2, y + 14, 'big', 0.5)
  const row = (label, n, at, font) => { text(label, x + 40, y + at, 'soft'); text(n, x + 170, y + at, font, 1) }
  row('Pontos', count, 42, 'gold')
  row('Uvas', g.grapes, 58, 'white')
  row('Recorde', shown || !best ? save.record : g.oldRecord, 74, 'white')
  button('again', drop)
  button('home', drop)
}

function drawFade() {
  const t = fade.t < 18 ? 1 - fade.t / 18 : (fade.t - 18) / 18
  const r = Math.hypot(viewW, viewH) * 0.55 * t
  ctx.fillStyle = '#131313'
  for (let y = 0; y < viewH; y += 2) {
    const d = y - viewH / 2
    const half = Math.abs(d) < r ? Math.round(Math.sqrt(r * r - d * d) / 2) * 2 : 0
    ctx.fillRect(0, y, Math.max(0, Math.round(viewW / 2 - half)), 2)
    ctx.fillRect(Math.round(viewW / 2 + half), y, viewW, 2)
  }
}

function render() {
  ctx.imageSmoothingEnabled = false
  if (upright) {
    rect(0, 0, viewW, viewH, '#1f2f55')
    text('Roda o telemóvel', viewW / 2, viewH / 2 - 7, 'big', 0.5)
  } else {
    if (room === 'home') drawHome()
    else drawGame()
    if (fade) drawFade()
  }
  screen_.imageSmoothingEnabled = false
  screen_.drawImage(page, 0, 0, canvas.width, canvas.height)
}

// ---------- Ecrã ----------

function resize() {
  const w = window.innerWidth
  const h = window.innerHeight
  upright = h > w * 1.15 && w < 700
  let s = h / VIEW_H
  if (w / s < MIN_W) s = w / MIN_W
  viewW = Math.min(MAX_W, Math.ceil(w / s))
  viewH = upright ? Math.ceil(h / s) : Math.min(330, Math.ceil(h / s))
  below = Math.round(Math.min(40, (viewH - VIEW_H) * 0.4))
  const free = Math.max(0, (w - viewW * s) / 2)
  safeL = Math.max(0, inset[0] - free) / s
  safeR = Math.max(0, inset[1] - free) / s
  // Amplia um número inteiro de vezes; o acerto final, menor do que um pixel, é do ecrã
  const k = Math.max(1, Math.ceil(s * (window.devicePixelRatio || 1) - 0.05))
  page.width = viewW
  page.height = viewH
  canvas.width = viewW * k
  canvas.height = viewH * k
  canvas.style.width = viewW * s + 'px'
  canvas.style.height = viewH * s + 'px'
  zoom = s
  if (game) { game.off = offset(); if (!game.dead) game.cam = clamp(game.cam < SEA ? landTop() : SEA, landTop(), SEA) }
  if (upright) setPause(true)
}

// Espaço da câmara do telemóvel, em pixels do ecrã; a app Android chama isto
window.setInset = (left, right) => { inset = [left, right]; resize() }

// Botão "voltar" do Android: devolve false quando é para sair da app
window.back = () => {
  if (fade) return true
  if (room === 'home') return false
  if (game.dead || game.paused) goTo(goHome)
  else setPause(true)
  return true
}

// ---------- Toques e teclas ----------

function where(e) {
  const r = canvas.getBoundingClientRect()
  return [(e.clientX - r.left) / zoom, (e.clientY - r.top) / zoom]
}

// Cada metade do ecrã é um botão: não é preciso acertar no desenho
function zoneAt(x, y) {
  if (canBubble()) {
    const [bx, by] = TOUCH.bubble.at()
    if (Math.hypot(x - bx - 28, y - by - 28) < 33) return 'bubble'
  }
  return x < viewW * 0.4 ? 'down' : 'up'
}

const playing = () => room === 'game' && !game.dead && !game.paused && !game.resume && !fade

function press(name) {
  if (!playing()) return
  if (name === 'up') game.jump = true
  if (name === 'down') game.drop = true
  if (name === 'bubble') usePower()
}

canvas.addEventListener('pointerdown', (e) => {
  e.preventDefault()
  wakeAudio()
  if (e.pointerType === 'touch' !== touchMode) touchMode = e.pointerType === 'touch'
  try { canvas.setPointerCapture(e.pointerId) } catch { /* toques simulados */ }
  const [x, y] = where(e)
  const b = buttonAt(x, y)
  if (b) { fingers.set(e.pointerId, b); return }
  if (!playing()) return
  if (!touchMode) { fingers.set(e.pointerId, e.button === 2 ? 'down' : 'up'); press(e.button === 2 ? 'down' : 'up'); return }
  const zone = zoneAt(x, y)
  fingers.set(e.pointerId, zone)
  press(zone)
})

canvas.addEventListener('pointermove', (e) => {
  const now = fingers.get(e.pointerId)
  if (!now || !touchMode || (now !== 'up' && now !== 'down') || !playing()) return
  const zone = zoneAt(...where(e))
  if (zone !== now && zone !== 'bubble') { fingers.set(e.pointerId, zone); press(zone) }
})

function lift(e) {
  const name = fingers.get(e.pointerId)
  fingers.delete(e.pointerId)
  if (!BUTTONS[name] || e.type === 'pointercancel' || fade) return
  if (buttonAt(...where(e)) === name) { pending = { name, left: 5 }; sounds.tap(); vibrate(8) }
}
canvas.addEventListener('pointerup', lift)
canvas.addEventListener('pointercancel', lift)
window.addEventListener('contextmenu', (e) => e.preventDefault())

const KEYS = { Space: 'up', ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', KeyE: 'bubble', ShiftLeft: 'bubble', ShiftRight: 'bubble' }

window.addEventListener('keydown', (e) => {
  if (e.repeat) { if (KEYS[e.code]) e.preventDefault(); return }
  wakeAudio()
  touchMode = false
  const ok = e.code === 'Space' || e.code === 'Enter'
  const name = KEYS[e.code]
  if (name) e.preventDefault()
  if (e.code === 'KeyM') return toggleSound()
  if (fade) return
  if (room === 'home') { if (ok) pending = { name: 'play', left: 5 } } else if (e.code === 'Escape' || e.code === 'KeyP') {
    if (isOver()) goTo(goHome)
    else setPause(!game.paused)
  } else if (isOver()) { if (ok || e.code === 'KeyR') pending = { name: 'again', left: 5 } } else if (game.paused) { if (ok) pending = { name: 'resume', left: 5 } } else if (name) {
    if (name !== 'bubble') keys[name] = true
    press(name)
  }
})
window.addEventListener('keyup', (e) => { if (KEYS[e.code] in keys) keys[KEYS[e.code]] = false })

const away = () => { fingers.clear(); keys.up = keys.down = false; if (room === 'game') setPause(true); if (audio) audio.suspend() }
window.addEventListener('blur', away)
document.addEventListener('visibilitychange', () => { if (document.hidden) away() })
window.addEventListener('focus', () => { if (audio && save.sound) audio.resume() })
window.addEventListener('resize', resize)

// ---------- Arranque ----------

let before = 0
let owed = 0

function loop(now) {
  requestAnimationFrame(loop)
  owed = Math.min(owed + (now - before) / (1000 / 60), 4)
  // Ecrãs de 60 Hz: um passo por imagem, sem tremer por causa de acertos de relógio
  if (Math.abs(owed - 1) < 0.1) owed = 1
  before = now
  while (owed >= 1) { step(); owed-- }
  render()
  playMusic(room === 'home' ? 'menu' : game.paused || game.dead ? null : game.course.legs[game.world || 0].world)
}

load()
resize()
sheet.onload = () => requestAnimationFrame((now) => { before = now; loop(now) })
sheet.src = 'sprites.png'
