// O telemóvel do topo passa uma partida gravada com as regras do jogo, à velocidade do jogo, até alguém carregar em
// 'Experimentar aqui'. Por trás do texto, cada secção tem um mundo onde a Julia vai correndo; nada disto depende do scroll.
// percurso.js é o course.js do jogo, com mundos mais curtos. O desenho é o da versão do GameMaker (scr_desenho).
'use strict'
{
const $ = (s, r = document) => r.querySelector(s)
const PARTIDA = {"seed":316708,"acts":".204j.108j.192j.11d29u8.n19.n.60u.46n.4n.3n.3n.3n.2n.3n.3n.3n.3n.3n.4n.4n.8n.24u.3u.2u.2u.2u.2u.u.2u.u.2u.u.u.2u.u.2u.u.2u.u.2u.u.2u.3u.2u.4u.4u.12u.23u.23u.23u.14u.64d17.16d.140j.133"}
const calmo = matchMedia('(prefers-reduced-motion:reduce)').matches
const novo = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.imageSmoothingEnabled = false; return g }
const fundo = novo(500, 232), frente = novo(1500, 696)
frente.scale(3, 3) // a frente desenha-se já ampliada, para a Julia rodar lisa
const folha = new Image()
let ctx = fundo
let viewW = 500, viewH = 232, topo = 0, topoMar = SEA, mais = 0, off = 0, longe = 0
let frame = 0

// ---------- A partida, passo a passo ----------

const course = new Course(PARTIDA.seed)
while (course.legs.length < 4) course.addLeg()
const BOLHA = course.legs[2].from * TILE + TILE
const passos = []
const LANCE = 256 // areia lisa antes da partida, para a Julia já ir a correr no topo da página
const saltos = [] // salpicos: { n, x }
const total = { n: 0 }

function gravar() {
  const acts = PARTIDA.acts.replace(/([a-z.])(\d+)/g, (_, c, n) => c.repeat(+n))
  const j = newJulia()
  let scroll = 0, uvas = 0, ang = 0, run = 0, jf = 0, bolha = 0
  const guardar = (v) => passos.push({ scroll, v, x: j.x, y: j.y, vy: j.vy, st: j.state, chao: j.ground, coyote: j.coyote, lift: j.lift && { ...j.lift }, ang, run, jf, uvas, bolha })
  for (scroll = -LANCE; scroll < 0; scroll += 2) { run += 0.2; guardar(2) }
  scroll = 0
  guardar(2)
  for (const c of acts) {
    const v = course.speed(scroll + JULIA_X)
    scroll += v
    const o = stepJulia(course, j, scroll, v, { jump: c === 'j', drop: c === 'd', up: c === 'u', down: c === 'n' || c === 'd' })
    if (o === 'jump' || o === 'leap') jf = 0
    if (o === 'splash' || o === 'leap') { jf = 0; saltos.push({ n: passos.length, x: scroll + j.x }) }
    if (bolha) bolha++
    else if (scroll + JULIA_X > BOLHA) bolha = 1
    for (const t of touching(course, j, scroll, bolha ? 9 : 0)) {
      if (t.type !== 'grape' && !bolha) continue
      t.gone = true
      t.foi = passos.length
      if (t.type === 'grape') uvas++
    }
    run += 0.2 * v / 2
    jf = Math.min(9, jf + 0.26)
    const lean = j.state === 'swim' ? clamp(j.vy * 7, -20, 20) : j.state === 'lift' ? clamp(j.vy * 16, -42, 0) : 0
    ang += (lean - ang) * (j.state === 'swim' ? 0.12 : 0.2)
    guardar(v)
  }
  total.n = passos.length - 1
}

// A câmara depende da altura do ecrã, por isso refaz-se a cada mudança de tamanho
function filmar() {
  let cam = topo, camV = 0, sair = false, dentro = 0
  const ritmo = 6.5 * (topoMar - topo) / SEA
  for (const p of passos) {
    const sea = course.legAt(p.scroll + p.x).sea
    if (p.st === 'lift') sair = true
    else if (!sea) sair = false
    const wet = sea && !sair && (p.st === 'swim' || (!p.coyote && !p.chao && p.vy >= 0 && p.y > GROUND - 30))
    if (p.st === 'lift') {
      const goal = Math.min(cam, mix(topoMar, topo, smooth((p.scroll + p.x - p.lift.x) / (p.lift.to - p.lift.x) * 1.12)))
      camV = goal - cam
      cam = goal
    } else {
      const goal = wet ? topoMar : topo
      camV += (clamp((goal - cam) * 0.1, -ritmo, ritmo) - camV) * 0.16
      cam += camV
      if (Math.abs(goal - cam) < 0.4 && Math.abs(camV) < 0.2) { cam = goal; camV = 0 }
      cam = clamp(cam, topo, topoMar)
    }
    p.cam = cam
    // A Julia desce para o mar mais fundo nos primeiros passos dentro de água e volta a subir ao sair
    dentro = p.st === 'swim' ? dentro + 1 : 0
    p.fundo = p.st === 'swim' ? mais * smooth(clamp(dentro / 50, 0, 1)) : p.st === 'lift' ? mais * (1 - smooth(clamp((p.scroll + p.x - p.lift.x) / (p.lift.to - p.lift.x), 0, 1))) : 0
  }
}

// ---------- Desenho ----------

function draw(name, i, x, y) {
  const s = ATLAS[name]
  const [sx, sy] = s.f[Math.max(0, Math.min(s.f.length - 1, Math.floor(i)))]
  ctx.drawImage(folha, sx, sy, s.w, s.h, Math.round(x), Math.round(y), s.w, s.h)
}
function part(name, sx, sy, w, h, x, y, dw = w, dh = h) {
  const s = ATLAS[name]
  ctx.drawImage(folha, s.f[0][0] + sx, s.f[0][1] + sy, w, h, Math.round(x), Math.round(y), dw, dh)
}
function rect(x, y, w, h, color) { ctx.fillStyle = color; ctx.fillRect(Math.round(x), Math.round(y), w, h) }
function text(s, x, y) {
  for (const c of String(s)) { draw('font_white', LETTERS[c][0], x - 1, y - 3); x += LETTERS[c][1] + 1 }
}
function strip(name, scroll, y) {
  const w = ATLAS[name].w
  for (let x = -(((Math.floor(scroll) % w) + w) % w); x < viewW; x += w) draw(name, 0, x, y)
}

function sky(world, scroll, cam) {
  const y = (slow) => Math.round(-(cam - topo) * slow) - topo
  if (world === 'desert') {
    rect(0, 0, viewW, viewH, '#378688')
    strip('bg2_back', scroll * 0.03, y(0.5))
    strip('bg2_cover', scroll * 0.06 + frame * 0.05, y(0.5) + topo)
    strip('bg2_1', scroll * 0.1, y(0.65))
    strip('bg2', scroll * 0.2, y(0.8))
  } else {
    rect(0, 0, viewW, viewH, '#29544d')
    strip('forest_back', scroll * 0.03, y(0.5))
    strip('forest_far', scroll * 0.1, y(0.6))
    const m = y(0.72), w = ATLAS.forest_mid.w
    if (m > 0) for (let x = -(Math.floor(scroll * 0.22) % w); x < viewW; x += w) part('forest_mid', 0, 0, w, 1, x, 0, w, m)
    strip('forest_mid', scroll * 0.22, m)
    strip('forest_rays', scroll * 0.05, y(0.5) + topo)
    strip('forest_near', scroll * 0.4, y(0.85))
    strip('forest_cover', scroll * 0.32, y(0.6) + topo)
  }
}

function sea(scroll, y) {
  if (y >= viewH) return
  ctx.beginPath()
  ctx.rect(0, y, viewW, viewH)
  ctx.clip()
  strip('bg3_back', scroll * 0.03, y)
  rect(0, y + 231, viewW, viewH, '#0acef9')
  // Os raios começam num corte: só aparecem quando a superfície já vai a sair do ecrã
  ctx.globalAlpha = clamp(1 - y / 40, 0, 1) ** 2
  draw('bg3_shine1', (frame / 6) % 20, viewW - 330, y)
  ctx.globalAlpha = 1
  strip('bg3_1', scroll * 0.12, y + mais)
  strip('bg3', scroll * 0.28, y + mais)
  if (viewH - y - mais > 232) rect(0, y + mais + 232, viewW, viewH, '#00396d')
  const up = Math.floor(frame * 0.35) % 232
  for (let b = y - up; b < viewH; b += 232) strip('bg3_bubbles', scroll * 0.6, b)
}

function buracos(left, cam) {
  for (let i = Math.floor(left / TILE) - 1; i * TILE < left + viewW + TILE; i++) if (!course.piece(i)) pit(i, i * TILE - Math.floor(left), cam)
}

// Onde o fundo do mar chega à parede de terra: por trás o fundo entra na parede, por cima a areia amontoa-se
const MONTE = [14, 12, 10, 9, 8, 7, 6, 5, 4, 4, 3, 3, 2, 2, 1, 1]
function margem(left, cam, atras) {
  const lx = Math.floor(left)
  const mar = (i) => course.legAt(i * TILE).sea
  for (let i = Math.max(1, Math.floor(left / TILE) - 1); i * TILE < left + viewW + TILE; i++) {
    const lv = course.level(i)
    if (lv === null || !mar(i)) continue
    for (const lado of [-1, 1]) {
      if (course.level(i + lado) === null || mar(i + lado)) continue
      const parede = (lado > 0 ? (i + 1) * TILE : i * TILE) - lx
      const y = SEA + mais + GROUND - STEP * lv - 9 - Math.floor(cam)
      if (atras) {
        const x = lado > 0 ? parede : parede - 3
        rect(x, y - 14, 3, 1, '#103138'); rect(x, y - 13, 3, 1, '#bfe4f2'); rect(x, y - 12, 3, 23, '#a7cfe1')
        rect(x, y + 11, 3, 3, '#8fbad2'); rect(x, y + 14, 3, 3, '#7ba8c3'); rect(x, y + 17, 3, viewH, '#386084')
        continue
      }
      MONTE.forEach((h, k) => {
        const x = lado > 0 ? parede - 1 - k : parede + k
        rect(x, y - h, 1, 1, '#131313'); rect(x, y - h + 1, 1, 1, '#e3e8f1'); rect(x, y - h + 2, 1, h + 1, k % 3 ? '#c7cfdd' : '#aab6cb')
      })
    }
  }
}

function ground(left, cam) {
  buracos(left, cam)
  margem(left, cam, true)
  for (let i = Math.floor(left / TILE); i * TILE < left + viewW; i++) {
    const p = course.piece(i)
    const x = i * TILE - Math.floor(left)
    if (!p) continue
    const base = (p.world === 'ocean' ? SEA + mais : 0) - Math.floor(cam)
    for (const [side, dx] of [['left', 0], ['right', 16]]) {
      const [kind, stain] = p[side]
      const s = side[0], y = base + 232 - 96
      if (y < viewH && y + 96 > 0) draw(`ground_${p.world}_${s}`, p.level * 7 + { flat: 0, flatin: 1, flatend: 2, step: 3, stepend: 4, cliff: 5, cliffend: 6 }[kind + stain], x + dx, y)
      for (let d = base + 232; d < viewH; d += 64) if (d > -64) draw(`deep_${p.world}_${s}`, kind === 'cliff' ? 1 : 0, x + dx, d)
    }
    if (p.world !== 'ocean' && base + 232 < viewH && p.left[0] !== 'cliff' && p.right[0] !== 'cliff') {
      for (let k = 0; k < 10; k++) {
        const h = Math.imul(i * 31 + k * 17 + 7, 0x9e3779b1) >>> 0
        if (h % 100 < 34) draw(`buried_${p.world}${(h >>> 8) % 4}`, 0, x + 2 + (h >>> 12) % 14, base + 232 + 6 + k * 24 + (h >>> 18) % 8)
      }
    }
  }
  margem(left, cam, false)
}

function pit(i, x, cam) {
  let a = i, b = i
  while (course.level(a - 1) === null) a--
  while (course.level(b + 1) === null) b++
  const low = Math.min(course.level(a - 1), course.level(b + 1))
  const [edge, c1, c2, c3] = course.legAt(i * TILE).world === 'desert' ? ['#5d2c28', '#4c2625', '#391f21', '#2a1719'] : ['#134c4c', '#391f21', '#2a1719', '#1f1113']
  const y = GROUND - STEP * low - Math.floor(cam)
  // O escuro entra quatro pixels por baixo das paredes, que têm o contorno recortado
  for (let k = i === a ? -4 : 0; k < TILE + (i === b ? 4 : 0); k += 2) {
    const lado = k < 0 || k >= TILE
    const jag = y + (lado ? 0 : [2, 0, 1, 3, 1, 0, 2, 1, 0, 3, 1, 2, 0, 1, 2, 1][k / 2])
    if (lado) rect(x + k, y - 3, 2, 5, edge); else rect(x + k, jag, 2, 2, '#131313')
    rect(x + k, jag + 2, 2, 4, edge); rect(x + k, jag + 6, 2, 7, c1); rect(x + k, jag + 12, 2, 8, c2); rect(x + k, jag + 18, 2, viewH, c3)
  }
}

// A luz da lanterna do peixe: um clarão que respira devagar, com o miolo mais forte
function lanterna(cx, cy) {
  const r = 7.5 + Math.sin(frame / 24) * 1.5
  for (const [rr, cor] of [[r, 'rgba(255,226,122,.28)'], [r * 0.55, 'rgba(255,246,196,.38)']]) {
    for (let m = -Math.floor(rr); m <= rr; m++) {
      const meia = Math.floor(Math.sqrt(rr * rr - m * m) + 0.5)
      if (meia > 0) rect(cx - meia, cy + m, meia * 2 + 1, 1, cor)
    }
  }
}

function fish(e, x, y, eu) {
  const s = ATLAS[e.name], art = ENEMIES[e.name].art
  if (e.name === 'fish4') return draw('fish4', Math.abs(x - eu) < 120 ? 1 : 0, x + art[0], y + art[1])
  if (e.name === 'fish2') lanterna(x + art[0] + 3, y + art[1] + 8)
  for (let c = 0; c < s.w; c += 4) {
    const k = Math.max(0, c / s.w - 0.3)
    part(e.name, c, 0, Math.min(4, s.w - c), s.h, x + art[0] + c, y + art[1] + Math.round(Math.sin(frame / 7 - c / 9) * 3 * k))
  }
  if (e.name === 'fish2') rect(x + art[0] + 1, y + art[1] + 9, 3, 2, 'rgba(255,246,168,.9)')
}

const CACOS = { desert: ['#33984b', '#5ac54f', '#1e6f50'], florest: ['#8a4836', '#5d2c28', '#b4b4b4'], pidgeon: ['#5d5d5d', '#858585', '#b4b4b4'] }

function things(p, n, left, cam, kind) {
  const lx = Math.floor(left), list = course.things
  for (let i = firstAt(list, left - 300); i < list.length && list[i].x < left + viewW + 60; i++) {
    const t = list[i]
    if (t.type !== kind) continue
    const ly = Math.floor(cam) - (course.legAt(t.x).sea ? mais : 0)
    if (t.foi !== undefined && n >= t.foi) {
      const d = n - t.foi
      if (kind === 'grape') { if (d < 32) draw('grapeDestroy', d / 2, t.x - lx - 24, t.y - ly - 24) } else if (d < 34) {
        const at = kind === 'enemy' ? enemyAt(t, passos[t.foi].scroll + JULIA_X) : { x: t.x, y: t.y - 8 }
        for (let k = 0; k < 14; k++) {
          const a = k / 14 * 6.28, v = 1.4 + (k * 7 % 5) * 0.35
          rect(at.x - lx + Math.cos(a) * v * d, at.y - ly + (Math.sin(a) * v - 1) * d + 0.045 * d * d, k % 3 ? 2 : 1, k % 3 ? 2 : 1, CACOS[t.name || t.world][k % 3])
        }
      }
      continue
    }
    if (kind === 'decor') draw(`decor_${t.world}${t.kind}`, 0, t.x - lx - 3, t.y - ly - 5)
    else if (kind === 'obstacle') draw(`obstacle_${t.world}${t.kind + 1}`, 0, t.x - lx - 16, t.y - ly - 23)
    else if (kind === 'grape') draw('grape', 0, t.x - lx - 8, t.y - ly - 8 + Math.round(Math.sin(frame / 16 + t.x) * 2))
    else {
      const at = enemyAt(t, p.scroll + JULIA_X), x = at.x - lx, y = at.y - ly
      if (x < -60 || x > viewW + 60) continue
      if (t.name === 'pidgeon') draw('pidgeon', (frame / 3) % 10, x - 13, y - 9)
      else fish(t, x, y, off + p.x)
    }
  }
}

// A superfície do mar: o desenho da água levado por uma onda que anda, com espuma nas cristas e uma faixa de luz
// atrás de cada uma. Repete-se de 736 em 736 colunas e de dois em dois segundos, em 60 imagens feitas uma a uma.
const ONDA = 736, ondas = []
function onda(k) {
  if (ondas[k]) return ondas[k]
  const c = document.createElement('canvas')
  c.width = ONDA; c.height = 24
  const antes = ctx
  ctx = c.getContext('2d')
  const volta = 2 * Math.PI * k / 60, tab = [], mod = (a, b) => ((a % b) + b) % b
  for (let i = 0; i < 92; i++) tab[i] = 1.6 * Math.sin(Math.PI * i / 46 - volta) + 0.9 * Math.sin(Math.PI * i / 23 + 2 * volta)
  const centro = 46 * (Math.PI / 2 + volta - 0.9) / (2 * Math.PI)
  for (let x = 0; x < ONDA; x++) {
    const col = x % 32, de = mod(centro - x - 3.92, 46) / 2
    for (let n = 0; n < 6; n++) {
      let y0 = n ? n * 4 - 3 : -3
      const y1 = n === 5 ? 19 : n * 4, fundura = n ? y0 + 1 : 0
      let s0 = y0 + Math.round(tab[(x * 2 + fundura * 3) % 92] * (1 - fundura / 50)), s1 = s0 + y1 - y0
      if (s0 < 0) { y0 -= s0; s0 = 0 }
      if (s1 > 19) { const mais = Math.min(s1 - 19, s1 - s0 + 1); part('wave', col, 19, 1, 1, x, 4 + y1 - mais, 1, mais); s1 = 19 }
      if (s1 < s0) continue
      part('wave', col, s0, 1, s1 - s0 + 1, x, 3 + y0)
      for (let f = de; f > -4; f -= 23) {
        const lo = Math.max(s0, Math.ceil(f), 2), hi = Math.min(s1, Math.floor(f + 3.92), 18)
        if (hi >= lo) part('wave_light', col, lo, 1, hi - lo + 1, x, 3 + y0 + lo - s0)
      }
    }
    const h = tab[(x * 2) % 92]
    if (h > 1.3) rect(x, 4 - Math.round(h), 1, 1, '#fff')
  }
  ctx = antes
  return ondas[k] = c
}
// Desenha-se atrás do chão e outra vez, meio transparente, por cima da Julia: no ecrã é uma água só
function water(left, y) {
  if (y < 1 || y - 23 >= viewH) return
  const img = onda(Math.floor(frame % 120 / 2)), x0 = ((Math.floor(left) % ONDA) + ONDA) % ONDA
  for (let x = -x0; x < viewW; x += ONDA) ctx.drawImage(img, x, y - 23)
}
function clip(a, b, make) {
  if (b <= a) return
  ctx.save(); ctx.beginPath(); ctx.rect(a, 0, b - a, viewH); ctx.clip(); make(); ctx.restore()
}

function julia(p, x, y, parada, corre) {
  ctx.save()
  ctx.translate(Math.round(x), Math.round(y))
  if (p.st === 'swim' || p.st === 'lift') {
    if (!parada) ctx.rotate(p.ang * Math.PI / 180)
    draw('player_swim', (frame / 6) % 10, -17, -14)
  } else if (p.st === 'run') draw('player_run', corre ? (frame * 0.2) % 8 : parada ? 0 : p.run % 8, -16, -16)
  else draw('player_jump', p.jf, -16, -16)
  ctx.restore()
}

function pintar(n) {
  const parada = false, passeio = 0
  const p = passos[n]
  const cam = Math.round(p.cam)
  const left = p.scroll - off + passeio
  const x = off + p.x, y = p.y + p.fundo - cam + (parada && p.st === 'swim' ? Math.round(Math.sin(frame / 20) * 2) : 0)
  const mares = course.legs.filter((l) => l.sea).map((l) => [Math.max(0, l.from * TILE - Math.floor(left)), Math.min(viewW, l.to * TILE - Math.floor(left))])
  const seaY = SEA - cam

  ctx = fundo
  if (seaY > 0) {
    const leg = course.legAt(p.scroll + JULIA_X)
    sky(leg.sea ? (p.scroll + JULIA_X < (leg.from + leg.to) / 2 * TILE ? 'desert' : 'florest') : leg.world, p.scroll + 500 + longe, cam)
  }
  for (const [a, b] of mares) clip(a - 4, b + 4, () => { water(left, seaY); sea(p.scroll, seaY); rect(0, Math.max(0, seaY), viewW, viewH, 'rgba(0,205,249,.16)') })

  ctx = frente
  ctx.clearRect(0, 0, viewW, viewH)
  ground(left, cam)
  // Só o cenário fica azulado
  if (seaY < viewH) {
    ctx.globalCompositeOperation = 'source-atop'
    for (const [a, b] of mares) rect(a, Math.max(0, seaY), Math.max(0, b - a), viewH, 'rgba(0,205,249,.16)')
    ctx.globalCompositeOperation = 'source-over'
  }
  things(p, n, left, cam, 'decor')
  things(p, n, left, cam, 'obstacle')
  things(p, n, left, cam, 'grape')
  things(p, n, left, cam, 'enemy')
  const f = (frame / 6) % 7
  if (p.bolha) { ctx.globalAlpha = 0.6; draw('bubble_colors', f, x - 22, y - 22); ctx.globalAlpha = 1 }
  julia(p, x, y, parada, passeio !== 0 || false)
  if (p.bolha) { draw('bubble', f, x - 22, y - 22); draw('bubble_bright', f, x - 22, y - 22) }
  if (seaY > -20 && seaY < viewH + 20) {
    ctx.globalAlpha = 0.6
    for (const [a, b] of mares) clip(a, b, () => water(left, seaY))
    ctx.globalAlpha = 1
  }
  for (const s of saltos) if (n >= s.n && n < s.n + 27) draw('splash', (n - s.n) * 0.22, s.x - left - 24, seaY - 45)

  {
    const world = course.legAt(p.scroll + p.x).world
    draw('hud', { desert: 0, florest: 1, ocean: 2 }[world], 6, 6)
    if (p.bolha) draw('scoreboard_bar', Math.max(0, 12 - p.bolha / 40), 6, 6)
    else if (p.uvas >= 10) draw('scoreboard_bar_full', (frame * 0.12) % 13, 6, 6)
    else draw('scoreboard_bar', p.uvas * 1.2, 6, 6)
    text(Math.max(0, Math.floor(p.scroll / 16)) + p.uvas * 5, 42, 17)
    text(p.uvas, 42, 46)
  }
}

const filmeDe = $('#filme').getContext('2d')
let passo = LANCE / 2
function telemovel(dt) {
  viewW = 500; viewH = 232
  passo += dt
  if (passo >= total.n) passo = LANCE / 2
  pintar(Math.floor(passo))
  const c = filmeDe.canvas
  filmeDe.imageSmoothingEnabled = false
  filmeDe.drawImage(fundo.canvas, 0, 0, c.width, c.height)
  filmeDe.drawImage(frente.canvas, 0, 0, c.width, c.height)
  const escuro = Math.max(1 - (passo - LANCE / 2) / 20, 1 - (total.n - passo) / 20)
  if (escuro > 0 && !calmo) { filmeDe.fillStyle = `rgba(19,19,19,${Math.min(1, escuro)})`; filmeDe.fillRect(0, 0, c.width, c.height) }
}

// ---------- Os mundos por trás do texto ----------

const sobe = (t) => 4 * t - t * t / 8 // o salto do jogo: 32 passos, 32 pixels de altura
const cenas = [...document.querySelectorAll('.cena')].map((el) => ({ el, g: el.getContext('2d'), mundo: el.dataset.mundo, x: 0, coisas: [], ate: 0, salto: -1, uvas: 0, bolha: 0, estalos: [], visivel: false }))

function medir() {
  for (const c of cenas) {
    const w = c.el.parentElement.clientWidth, h = c.el.parentElement.clientHeight
    c.s = innerWidth < 700 ? 2 : 3
    c.w = Math.ceil(w / c.s)
    c.h = Math.ceil(h / c.s)
    // O cenário faz-se em pequeno e amplia-se de uma vez; a Julia desenha-se por cima já no tamanho final, para rodar lisa
    c.k = c.s * (devicePixelRatio > 1 ? 2 : 1)
    c.longe = novo(c.w, c.h)
    c.el.width = c.w * c.k
    c.el.height = c.h * c.k
    c.el.style.width = c.w * c.s + 'px'
    c.el.style.height = c.h * c.s + 'px'
    c.g.imageSmoothingEnabled = false
    c.eu = Math.round(clamp(c.w * 0.14, 34, 90))
    c.chao = c.h - (c.mundo === 'desert' ? 50 : c.mundo === 'praia' ? 24 : 34)
    c.pintada = false
  }
}

const uvasSalto = (c, x, v) => { for (const t of [7, 16, 25]) c.coisas.push({ uva: 1, x: x + (t - 16) * v, y: -17 - sobe(t) }) }
let vez = 0
function encher(c, v) {
  while (c.ate < c.x + c.w + 80) {
    vez++
    if (c.mundo === 'desert') {
      const x = c.ate + 190 + (vez * 67) % 120
      c.coisas.push({ pedra: vez % 4, x })
      if (vez % 2) uvasSalto(c, x, v)
      c.ate = x
    } else if (c.mundo === 'florest') {
      // Dez uvas, a bolha, três coisas que se partem e, já sem ela, um salto
      const x = c.ate + 40
      for (let k = 0; k < 10; k++) c.coisas.push({ uva: 1, x: x + k * 20, y: -18 })
      for (let k = 0; k < 3; k++) c.coisas.push({ pedra: (vez + k) % 4, x: x + 310 + k * 95, parte: 1 })
      c.coisas.push({ pedra: vez % 4, x: x + 760 })
      uvasSalto(c, x + 760, v)
      c.ate = x + 850
    } else {
      const x = c.ate + 60 + (vez * 53) % 90
      c.coisas.push({ pedra: vez % 4, x })
      if (vez % 3 === 0) for (let k = 0; k < 4; k++) c.coisas.push({ uva: 1, x: x + k * 24, nada: 1 })
      c.ate = x + (vez % 3 ? 0 : 60)
    }
  }
  c.coisas = c.coisas.filter((t) => t.x > c.x - 60)
}
const nado = (x) => -62 + Math.sin(x / 70) * 16

function andar(c, dt) {
  const v = c.mundo === 'florest' ? 2.5 : 2
  c.x += v * dt
  encher(c, v)
  const eu = c.x + c.eu
  if (c.salto >= 0 && (c.salto += dt) >= 32) c.salto = -1
  if (c.salto < 0 && c.mundo !== 'ocean') {
    const p = c.coisas.find((t) => t.pedra !== undefined && !t.parte && t.x > eu)
    if (p && p.x - eu <= 16 * v) c.salto = 0
  }
  if (c.bolha && (c.bolha += dt) > 235) c.bolha = 0
  const y = c.mundo === 'ocean' ? nado(eu) : -12 - (c.salto >= 0 ? sobe(c.salto) : 0)
  for (const t of c.coisas) {
    if (t.foi) { t.foi += dt; continue }
    if (t.uva && Math.abs(t.x - eu) < 9 && Math.abs((t.nada ? nado(t.x) : t.y) - y) < 26) { t.foi = 0.01; if (t.y === -18 && ++c.uvas % 10 === 0) c.bolha = 1 }
    if (t.parte && t.x - eu < 20) t.foi = 0.01
  }
}

function solo(c, mundo) {
  const lx = Math.floor(c.x), base = c.chao - GROUND
  for (let i = Math.floor(lx / TILE); i * TILE < lx + c.w; i++) {
    const x = i * TILE - lx, m = ((i % 11) + 11) % 11
    draw(`ground_${mundo}_l`, m === 3 ? 2 : m === 4 || m === 5 ? 1 : 0, x, base + 136)
    draw(`ground_${mundo}_r`, m === 5 ? 2 : m === 3 || m === 4 ? 1 : 0, x + 16, base + 136)
    for (let d = base + 232; d < c.h; d += 64) for (const [l, dx] of [['l', 0], ['r', 16]]) draw(`deep_${mundo}_${l}`, 0, x + dx, d)
  }
}

function cenario(c) {
  ctx = c.longe
  viewW = c.w; viewH = c.h
  // O desenho do jogo encosta em baixo; o que sobra em cima leva a primeira linha dele, esticada
  const b = c.chao - GROUND
  if (c.mundo === 'desert') {
    rect(0, 0, viewW, viewH, '#378688')
    strip('bg2_back', c.x * 0.03, b); strip('bg2_cover', c.x * 0.06 + frame * 0.05, 0)
    strip('bg2_1', c.x * 0.1, b); strip('bg2', c.x * 0.2, b)
  } else if (c.mundo === 'florest') {
    rect(0, 0, viewW, viewH, '#29544d')
    strip('forest_back', c.x * 0.03, b); strip('forest_far', c.x * 0.1, b)
    const w = ATLAS.forest_mid.w
    if (b > 0) for (let x = -(Math.floor(c.x * 0.22) % w); x < viewW; x += w) part('forest_mid', 0, 0, w, 1, x, 0, w, b)
    strip('forest_mid', c.x * 0.22, b); strip('forest_rays', c.x * 0.05, 0)
    strip('forest_near', c.x * 0.4, b); strip('forest_cover', c.x * 0.32, 0)
  } else if (c.mundo === 'ocean') {
    strip('bg3_back', c.x * 0.03, 0); rect(0, 231, viewW, viewH, '#0acef9')
    draw('bg3_shine1', (frame / 6) % 20, viewW - 330, 0)
    strip('bg3_1', c.x * 0.12, b); strip('bg3', c.x * 0.28, b)
    for (let y = -(Math.floor(frame * 0.35) % 232); y < viewH; y += 232) strip('bg3_bubbles', c.x * 0.6, y)
  } else {
    rect(0, 0, viewW, viewH, '#1f2f55')
    for (let k = 0; k < viewW * b / 1500; k++) { const h = Math.imul(k + 5, 0x9e3779b1) >>> 0; rect(h % viewW, (h >>> 11) % b, 1, 1, h & 1024 ? '#c7cfdd' : '#657392') }
    strip('menu_sky', 120 + frame * 0.04, b)
  }
  solo(c, c.mundo === 'praia' ? 'desert' : c.mundo)
  if (c.mundo === 'ocean') rect(0, c.chao - 10, viewW, viewH, 'rgba(0,205,249,.16)')

  const lx = Math.floor(c.x)
  for (const t of c.coisas) {
    const x = t.x - lx
    if (x > viewW + 40) continue
    if (t.uva) {
      const y = c.chao + (t.nada ? nado(t.x) : t.y)
      if (!t.foi) draw('grape', 0, x - 8, y - 8 + Math.round(Math.sin(frame / 16 + t.x) * 2))
      else if (t.foi < 32) draw('grapeDestroy', t.foi / 2, x - 24, y - 24)
    } else if (!t.foi) draw(`obstacle_${c.mundo}${t.pedra + 1}`, 0, x - 16, c.chao - 23)
    else if (t.foi < 34) for (let k = 0; k < 14; k++) {
      const a = k / 14 * 6.28, v = 1.4 + (k * 7 % 5) * 0.35, d = t.foi
      rect(x + Math.cos(a) * v * d, c.chao - 8 + (Math.sin(a) * v - 1) * d + 0.045 * d * d, k % 3 ? 2 : 1, k % 3 ? 2 : 1, CACOS[c.mundo][k % 3])
    }
  }
  ctx = c.g
  ctx.setTransform(1, 0, 0, 1, 0, 0)
  ctx.drawImage(c.longe.canvas, 0, 0, c.el.width, c.el.height)
  if (c.mundo === 'praia') return
  ctx.setTransform(c.k, 0, 0, c.k, 0, 0)
  const f = (frame / 6) % 7
  if (c.mundo === 'ocean') {
    ctx.save()
    ctx.translate(c.eu, Math.round(c.chao + nado(c.x + c.eu)))
    ctx.rotate(Math.cos((c.x + c.eu) / 70) * 0.2)
    draw('player_swim', (frame / 6) % 10, -17, -14)
    ctx.restore()
  } else {
    const y = c.chao - 13 - (c.salto >= 0 ? sobe(c.salto) : 0)
    if (c.bolha) { ctx.globalAlpha = 0.6; draw('bubble_colors', f, c.eu - 22, y - 22); ctx.globalAlpha = 1 }
    if (c.salto >= 0) draw('player_jump', Math.min(9, c.salto * 0.26), c.eu - 16, y - 16)
    else draw('player_run', calmo ? 0 : (c.x / 10) % 8, c.eu - 16, y - 16)
    if (c.bolha) { draw('bubble', f, c.eu - 22, y - 22); draw('bubble_bright', f, c.eu - 22, y - 22) }
  }
}

// ---------- Os peixes ----------

const PEIXES = [['fish1', 'Espadarte', 'É o mais rápido.'], ['fish2', 'Tamboril', 'A luz vê-se antes dele.'], ['fish3', 'Raia', 'Vem às ondas.'], ['fish4', 'Peixe-balão', 'Incha quando chegas perto.']]
$('.peixes').innerHTML = PEIXES.map(([n, nome, t]) => `<li><canvas width="84" height="56" data-n="${n}" aria-hidden="true"></canvas><h3>${nome}</h3><p>${t}</p></li>`).join('')
const tanques = [...document.querySelectorAll('.peixes canvas')].map((c) => ({ c, g: c.getContext('2d'), n: c.dataset.n, perto: false }))
for (const q of tanques) { const li = q.c.parentElement; li.onpointerenter = () => { q.perto = true }; li.onpointerleave = () => { q.perto = false } }
function aquario() {
  for (const q of tanques) {
    ctx = q.g
    ctx.clearRect(0, 0, 84, 56)
    const art = ENEMIES[q.n].art
    const y = { fish1: 0, fish2: Math.sin(frame / 40) * 3, fish3: Math.sin(frame / 18) * 7, fish4: Math.sin(frame / 30) * 5 }[q.n]
    const x = { fish1: Math.sin(frame / 16) * 4, fish2: Math.sin(frame / 55) * 7, fish3: 0, fish4: 0 }[q.n]
    fish({ name: q.n }, 42 + x, 28 + y, q.perto || frame % 260 > 150 ? 42 : 9999)
  }
}

// ---------- Relógio ----------

const vivos = new IntersectionObserver((es) => { for (const e of es) { const c = cenas.find((q) => q.el === e.target); if (c) c.visivel = e.isIntersecting; else filmeVisivel = e.isIntersecting } })
let filmeVisivel = true, aJogar = false, antes = 0
function ciclo(t) {
  requestAnimationFrame(ciclo)
  const dt = calmo ? 0 : Math.min(4, (t - antes) / (1000 / 60))
  antes = t
  frame += dt
  if (filmeVisivel && !aJogar) telemovel(dt)
  for (const c of cenas) {
    if (!c.visivel || (calmo && c.pintada)) continue
    if (c.mundo !== 'praia') andar(c, dt)
    cenario(c)
    c.pintada = true
    if (c.mundo === 'ocean') aquario()
  }
}

// ---------- Jogar ----------

$('.jogar').addEventListener('click', () => {
  aJogar = true
  const j = document.createElement('iframe')
  j.src = 'jogo/'
  j.title = "Julia's Adventures"
  j.allow = 'autoplay'
  j.onload = () => {
    const w = j.contentWindow
    w.focus()
    // Já se carregou em 'Experimentar aqui': assim que o jogo tira o loading, começa sem passar pelo menu
    const olhar = setInterval(() => {
      if (w.document.getElementById('espera')) return
      clearInterval(olhar)
      const tecla = (tipo) => w.dispatchEvent(new w.KeyboardEvent(tipo, { keyCode: 13, which: 13, key: 'Enter', code: 'Enter', bubbles: true }))
      setTimeout(() => tecla('keydown'), 250)
      setTimeout(() => tecla('keyup'), 350)
    }, 100)
  }
  $('.tele').replaceChildren(j)
})
// Com o rato por cima do jogo a página continua a deslizar
addEventListener('message', (e) => {
  if (e.source === $('.tele iframe')?.contentWindow && typeof e.data?.roda === 'number') scrollBy(0, e.data.roda)
})

gravar()
filmar()
medir()
addEventListener('resize', medir)
folha.onload = () => {
  for (const c of cenas) vivos.observe(c.el)
  vivos.observe($('.tele'))
  requestAnimationFrame((t) => { antes = t; ciclo(t) })
}
folha.src = 'sprites.png'
}
