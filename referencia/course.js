// O percurso e as regras do jogo. Não desenha nada: tools/check.js corre este mesmo ficheiro
// para provar que tudo tem passagem.
//
// O percurso faz-se em três passos, por esta ordem:
//   1. route*    só o terreno: alturas, buracos, zonas calmas e difíceis
//   2. fill*     obstáculos, inimigos e uvas, já a saber o terreno todo
//   3. piece     que desenho leva cada bloco, já com os dois vizinhos conhecidos
// A mesma semente dá sempre o mesmo percurso.
'use strict'

const TILE = 32
const STEP = 16 // altura de um degrau
const GROUND = 209 // linha dos pés no nível 0; a faixa de cima do chão começa 8 pixels acima
const SEA = 232 // superfície da água; o mar é o andar de baixo
const JULIA_X = 64
const GRAVITY = 0.25
const JUMP = 4
const AIR = 32 // passos que dura um salto no mesmo nível
const SWIM = 3
const COYOTE = 5 // passos em que ainda se salta depois de sair da borda
const BUFFER = 8 // passos em que se lembra um toque dado cedo demais
const BUBBLE_TIME = 480
const GRAPES_TO_POWER = 10
const WORLDS = ['desert', 'ocean', 'florest', 'ocean']
const SPEEDS = [2, 2.25, 2.5, 2.75, 3, 3.25, 3.45, 3.65, 3.85, 4] // o último é o limite
const LAST_SPEED = SPEEDS.length - 1

// Caixas de choque, a contar do centro do desenho: esquerda, cima, direita, baixo
const BODY = { land: [-5, -11, 5, 13], swim: [-11, -5, 11, 6] }
const OBSTACLES = {
  desert: [[-4, -14, 4, 0], [-4, -20, 4, 0], [-4, -16, 8, 0], [-5, -20, 6, 0]],
  florest: [[-6, -15, 6, 0], [-6, -17, 6, 0], [-6, -20, 6, 0], [-6, -15, 6, 0]],
  ocean: [[-5, -17, 5, 0], [-7, -13, 7, 0], [-8, -13, 8, 0], [-5, -23, 6, 0]],
}
// ratio: quanto andam mais do que o chão. Com isso sabe-se ao certo onde se cruzam com a Julia
const ENEMIES = {
  pidgeon: { ratio: 0.5, box: [-7, -3, 6, 5], art: [-13, -9, 13, 9] },
  fish1: { ratio: 0.9, box: [-28, -7, 28, 9], art: [-37, -17, 37, 18] },
  fish2: { ratio: 0.4, box: [-15, -8, 16, 12], art: [-23, -15, 24, 15] },
  fish3: { ratio: 0.5, box: [-26, -11, 6, 12], art: [-30, -19, 31, 20] },
  fish4: { ratio: 0.15, box: [-14, -11, 14, 12], art: [-16, -13, 17, 14] },
}

const clamp = (v, a, b) => Math.max(a, Math.min(b, v))
const mix = (a, b, t) => a + (b - a) * t
const smooth = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t) }

function random(seed) {
  let s = seed >>> 0
  const next = () => {
    s = (s + 0x6d2b79f5) >>> 0
    let t = Math.imul(s ^ (s >>> 15), 1 | s)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
  next.range = (a, b) => a + next() * (b - a)
  next.int = (a, b) => a + Math.floor(next() * (b - a + 1))
  next.pick = (list) => list[Math.floor(next() * list.length)]
  next.chance = (p) => next() < p
  return next
}

// Altura do salto ao fim de t passos
const rise = (t) => JUMP * t - GRAVITY * t * (t - 1) / 2

class Course {
  constructor(seed) {
    this.seed = seed >>> 0
    this.levels = [] // nível de cada bloco; null é um buraco
    this.stains = []
    this.owner = [] // a que mundo pertence cada bloco
    this.legs = [] // um por mundo atravessado
    this.things = [] // obstáculos, inimigos, uvas e enfeites, por ordem
    this.addLeg()
  }

  extend(x) { while (this.levels.length * TILE < x + 8 * TILE) this.addLeg() }

  legAt(x) {
    const i = Math.max(0, Math.floor(x / TILE))
    if (this.owner[i]) return this.owner[i]
    let n = this.legs.length - 1
    while (n > 0 && i < this.legs[n].from) n--
    if (i < this.levels.length) this.owner[i] = this.legs[n]
    return this.legs[n]
  }

  // Sobe aos poucos nos primeiros blocos de cada mundo
  speed(x) {
    const leg = this.legAt(x)
    const before = SPEEDS[clamp(leg.n - 1, 0, LAST_SPEED)]
    return mix(before, leg.speed, smooth((x / TILE - leg.from) / 12))
  }

  level(i) { return i < 0 ? this.levels[0] : this.levels[i] }

  // Linha dos pés no ponto x, ou null se não houver chão
  surface(x) {
    const i = Math.floor(x / TILE)
    const level = this.level(i)
    if (level === null || level === undefined) return null
    return GROUND - STEP * level + (this.legAt(x).sea ? SEA : 0)
  }

  // A linha de chão mais alta entre dois pontos
  highest(a, b) {
    let top = null
    for (let i = Math.floor(a / TILE); i <= Math.floor(b / TILE); i++) {
      const y = this.surface(i * TILE)
      if (y !== null && (top === null || y < top)) top = y
    }
    return top
  }

  addLeg() {
    const n = this.legs.length
    const world = WORLDS[n % WORLDS.length]
    const speed = SPEEDS[Math.min(n, LAST_SPEED)]
    const sea = world === 'ocean'
    const seconds = n === 0 ? 24 : sea ? 24 : 28
    const leg = { n, world, sea, speed, from: this.levels.length, size: Math.round(speed * 60 * seconds / TILE), hard: clamp(0.12 + n * 0.1, 0, 1) }
    this.legs.push(leg)
    const rnd = random(this.seed ^ Math.imul(n + 1, 0x9e3779b1))
    if (sea) {
      this.routeSea(leg, rnd)
      this.fillSea(leg, rnd)
    } else {
      this.routeLand(leg, rnd)
      this.fillLand(leg, rnd)
    }
    this.decorate(leg, rnd)
    leg.to = this.levels.length
    this.things.sort((a, b) => a.x - b.x)
  }

  // ---------- Terra ----------

  // Passos que se dão a quem joga entre cair de um salto e ter de dar o seguinte
  react(leg) { return Math.round(mix(32, 11, leg.hard)) }

  routeLand(leg, rnd) {
    const v = leg.speed
    const react = this.react(leg)
    const tread = Math.ceil((AIR * 0.8 + react) * v / TILE) // patamar entre dois saltos
    const after = Math.ceil((AIR + react) * v / TILE)
    const widest = Math.floor(((AIR - 9) * v + 18) / TILE) // buraco mais largo com 9 passos de folga
    const out = this.levels
    leg.zones = []
    let level = 0
    const flat = (k) => { for (let i = 0; i < k; i++) out.push(level) }
    const hole = (k) => { for (let i = 0; i < k; i++) out.push(null) }
    const zone = (calm, tension, make) => {
      const from = out.length
      make()
      leg.zones.push({ from, to: out.length, calm, tension })
    }
    const change = () => { level = clamp(level + (level === 0 ? 1 : level === 3 ? -1 : rnd.pick([-1, 1])), 0, 3) }
    const shapes = {
      plain: () => flat(rnd.int(after + 2, after * 2 + 2)),
      stairs: () => {
        const up = level < 2
        for (let i = rnd.int(1, up ? 3 - level : level); i > 0; i--) {
          level += up ? 1 : -1
          flat(up ? tread + rnd.int(0, 1) : rnd.int(2, 4))
        }
        flat(rnd.int(1, 3))
      },
      hill: () => {
        if (level > 2) { level--; flat(3) }
        level++
        flat(tread + rnd.int(1, after))
        level--
        flat(rnd.int(3, 5))
      },
      valley: () => {
        if (level === 0) { level++; flat(tread + 1) }
        level--
        flat(tread + rnd.int(1, after))
        level++
        flat(tread + 1)
      },
      hole: () => {
        flat(Math.ceil(react * v / TILE) + 1)
        hole(rnd.int(1, widest))
        if (rnd.chance(0.4)) change()
        flat(after + rnd.int(0, 2))
      },
      islands: () => {
        flat(Math.ceil(react * v / TILE) + 1)
        for (let i = rnd.int(1, 2); i > 0; i--) {
          hole(rnd.int(1, Math.max(1, widest - 1)))
          if (rnd.chance(0.5)) change()
          flat(tread + rnd.int(0, 1))
        }
        hole(1)
        flat(after)
      },
    }
    // O ritmo: aperta aos poucos, chega ao ponto alto e descansa
    const beat = [0.25, 0.5, 0.75, 1, 0, 0.45, 0.8, 0]
    const end = leg.from + leg.size
    zone(true, 0, () => flat(leg.n === 0 ? 11 : 9))
    let last = ''
    for (let k = 0; out.length < end; k++) {
      const tension = beat[k % beat.length] * leg.hard
      if (!beat[k % beat.length]) { zone(true, 0, () => flat(rnd.int(5, 7))); continue }
      const names = ['plain', 'stairs', 'hill']
      if (level > 0) names.push('valley', 'stairs')
      if (leg.n > 0 || k > 2) names.push('hole', 'hole')
      if (tension > 0.4) names.push('islands', 'plain')
      const name = rnd.pick(names.filter((s) => s !== last))
      last = name
      zone(false, tension, shapes[name])
    }
    // Volta ao nível do mar para a praia
    zone(true, 0, () => {
      while (level > 0) { level--; flat(2) }
      flat(6)
    })
  }

  fillLand(leg, rnd) {
    const v = leg.speed
    const react = this.react(leg)
    const runs = []
    for (let i = leg.from; i < this.levels.length; i++) {
      const r = runs[runs.length - 1]
      const level = this.levels[i]
      if (r && r.level === level) r.to = i + 1
      else runs.push({ level, from: i, to: i + 1 })
    }
    const zoneAt = (x) => leg.zones.find((z) => x < z.to * TILE) || leg.zones[leg.zones.length - 1]
    let free = leg.from * TILE + 6 * TILE // a partir daqui a Julia está de certeza no chão e já viu o que vem
    if (leg.n === 0) free += 5 * TILE
    for (let k = 0; k < runs.length; k++) {
      const run = runs[k]
      const a = run.from * TILE
      const b = run.to * TILE
      const next = runs[k + 1]
      if (run.level === null) {
        // O salto mais tardio sai da borda e cai um salto inteiro depois
        free = Math.max(free, a + 9 + (AIR + 5) * v + react * v * 0.6)
        this.arc((a + b) / 2, runs[k - 1].level, v, leg, rnd, 0.5)
        continue
      }
      const before = runs[k - 1]
      if (before && before.level !== null && before.level < run.level) {
        free = Math.max(free, a - 14 + AIR * v + react * v * 0.6)
        this.arc(a + 2, before.level, v, leg, rnd, 0.25)
      } else if (before && before.level !== null) free = Math.max(free, a + 9 + 12 * v)
      const jumpNext = next && (next.level === null || next.level > run.level)
      const limit = jumpNext ? b - (27 + react) * v : b - 20
      const y = GROUND - STEP * run.level
      for (let guard = 0; guard < 40; guard++) {
        let x = Math.max(free + 12 + 6 * v, a + 20)
        const zone = zoneAt(x)
        if (zone.calm) {
          const stop = Math.min(b, zone.to * TILE)
          if (stop - free > 5 * TILE && rnd.chance(mix(0.7, 0.4, leg.hard))) this.line(Math.max(a + 24, free + 16), stop - 24, y, rnd)
          free = Math.max(free, zone.to * TILE)
          if (zone.to * TILE >= b) break
          continue
        }
        if (leg.n === 0) x += rnd.range(1, 4) * TILE
        x += rnd.range(0, mix(8, 0.5, zone.tension)) * TILE * rnd()
        x = Math.ceil(x / 8) * 8
        if (x > limit) break
        const roll = rnd()
        if (roll < 0.16 && leg.n > 0 && this.enemy('pidgeon', x, y - 10, 'dive')) {
          this.arc(x, run.level, v, leg, rnd, 0.3)
          free = x + 27 * v + react * v
        } else if (roll < 0.28 && zone.tension > 0.1 && x + 14 * v < b && this.enemy('pidgeon', x + 6 * v, y - 60, 'level')) {
          if (rnd.chance(0.6)) this.line(x - 30, x + 40, y, rnd)
          free = x + 20 * v
        } else {
          const wide = v >= 2.5 && zone.tension > 0.45 && x + 16 <= limit && x + 36 < b && rnd.chance(0.35)
          const small = [0, 2, leg.world === 'florest' ? 3 : 0, 1]
          const kind = leg.n === 0 ? rnd.pick([0, 0, 2]) : wide ? rnd.pick(small.slice(0, 2)) : rnd.int(0, 3)
          this.obstacle(leg.world, x, y, wide && leg.world === 'florest' ? rnd.pick([0, 1, 3]) : kind)
          if (wide) this.obstacle(leg.world, x + 16, y, 0)
          this.arc(x + (wide ? 8 : 0), run.level, v, leg, rnd, 0.4)
          free = x + (wide ? 16 : 0) + (27 + react) * v
        }
      }
    }
  }

  obstacle(world, x, y, kind) { this.things.push({ type: 'obstacle', world, kind, x, y }) }

  // Uvas ao longo do salto certo por cima de x
  arc(x, level, v, leg, rnd, chance) {
    if (!rnd.chance(chance * mix(1.25, 0.6, leg.hard))) return
    const ts = rnd.chance(0.5) ? [8, 16, 24] : [5, 12, 20, 27]
    const list = ts.map((t) => ({ type: 'grape', x: x + (t - 16) * v, y: GROUND - STEP * level - 17 - rise(t) }))
    if (list.every((g) => g.x < this.levels.length * TILE - 8 && this.roomFor(g))) this.things.push(...list)
  }

  // Uvas em fila, a acompanhar o chão
  line(a, b, y, rnd) {
    const k = Math.min(rnd.int(3, 5), Math.floor((b - a) / 22))
    const from = a + Math.max(0, (b - a - k * 22) * rnd())
    for (let i = 0; i < k; i++) {
      const g = { type: 'grape', x: from + i * 22, y: y - 18 }
      if (this.roomFor(g)) this.things.push(g)
    }
  }

  // Uma uva não fica dentro do chão nem em cima de um obstáculo ou de outra uva
  roomFor(g) {
    for (const dx of [-8, 8]) {
      const y = this.surface(g.x + dx)
      if (y !== null && g.y + 9 > y - 4) return false
    }
    return !this.things.some((t) => {
      if (t.type === 'grape') return Math.abs(t.x - g.x) < 17 && Math.abs(t.y - g.y) < 17
      if (t.type !== 'obstacle') return false
      const box = OBSTACLES[t.world][t.kind]
      return g.x + 9 > t.x + box[0] - 3 && g.x - 9 < t.x + box[2] + 3 && g.y + 9 > t.y + box[1] - 3
    })
  }

  // Só fica se, em todo o caminho que se vê, não atravessar chão nem obstáculos
  enemy(name, x, y, path, size = 0) {
    const e = { type: 'enemy', name, x, y, path, size }
    const art = ENEMIES[name].art
    const sea = y > SEA
    for (let ahead = 560; ahead > -130; ahead -= 6) {
      const at = enemyAt(e, x - ahead)
      if (at.x > x - ahead + 520 || at.x < x - ahead - 90) continue
      if (sea && at.y + art[1] < SEA + 2) return false
      for (const dx of [art[0] + 4, 0, art[2] - 4]) {
        const s = this.surface(at.x + dx)
        const under = sea ? s : s === null ? null : s - 2
        if (under !== null && at.y + ENEMIES[name].box[3] + 1 > under && (sea || this.legAt(at.x + dx).sea === false)) return false
      }
      for (const t of this.near(at.x, 60)) {
        if (t.type !== 'obstacle') continue
        const box = OBSTACLES[t.world][t.kind]
        if (at.x + art[2] - 3 > t.x + box[0] && at.x + art[0] + 3 < t.x + box[2] && at.y + ENEMIES[name].box[3] + 2 > t.y + box[1]) return false
      }
    }
    this.things.push(e)
    return true
  }

  near(x, reach) { return this.things.filter((t) => Math.abs(t.x - x) < reach) }

  // ---------- Mar ----------

  routeSea(leg, rnd) {
    const out = this.levels
    const end = leg.from + leg.size
    let level = 0
    const flat = (k) => { for (let i = 0; i < k; i++) out.push(level) }
    flat(11)
    while (out.length < end - 14) {
      level = clamp(level + rnd.pick(level === 0 ? [1] : level === 3 ? [-1] : [-1, 1, 1]), 0, 3)
      flat(rnd.int(2, 6))
    }
    while (level > 0) { level--; flat(2) }
    flat(12)

    // O canal: por onde se passa sempre. Sobe e desce devagar, sem nunca pedir mais do que a Julia nada
    const v = leg.speed
    leg.lane = []
    leg.zones = []
    const beat = [0.3, 0.6, 1, 0, 0.5, 0.9, 0]
    let x = leg.from * TILE
    let y = SEA + 78
    leg.lane.push([x, y])
    x += 10 * TILE
    leg.lane.push([x, y])
    const calmFrom = (out.length - 6) * TILE - 80 * v
    for (let k = 0; ; k++) {
      const b = beat[k % beat.length]
      const frames = rnd.range(mix(85, 60, leg.hard), 100)
      const to = x + frames * v
      if (to > calmFrom) break
      const room = mix(38, 21, b * leg.hard)
      const low = this.highest(x - TILE, to + TILE) - 14 - room
      const reach = 1.15 * frames
      const high = SEA + 14 + room
      // De preferência muda de lado, para obrigar a nadar
      const mid = (low + high) / 2
      const want = y < mid ? rnd.range(mid, low) : rnd.range(high, mid)
      const goal = b === 0 ? clamp(mid, y - 40, y + 40) : clamp(want, y - reach, y + reach)
      leg.zones.push({ x, to, tension: b * leg.hard, calm: b === 0, room })
      x = to
      y = clamp(goal, high, low)
      leg.lane.push([x, y])
    }
    leg.lane.push([out.length * TILE, y])
  }

  laneAt(leg, x) {
    const l = leg.lane
    for (let i = 1; i < l.length; i++) if (x <= l[i][0]) return mix(l[i - 1][1], l[i][1], smooth((x - l[i - 1][0]) / (l[i][0] - l[i - 1][0])))
    return l[l.length - 1][1]
  }

  fillSea(leg, rnd) {
    const v = leg.speed
    let last = ''
    let next = leg.lane[1][0] + 40
    for (const z of leg.zones) {
      if (z.calm) {
        if (rnd.chance(mix(1, 0.6, leg.hard))) this.swimLine(leg, z.x + 20, z.to, rnd)
        next = Math.max(next, z.to)
        continue
      }
      let grapes = rnd.chance(mix(0.5, 0.25, leg.hard))
      while (next < z.to) {
        const x = next
        next += mix(96, 38, z.tension) * v * rnd.range(0.85, 1.2)
        const y = this.laneAt(leg, x)
        const name = rnd.pick(['fish1', 'fish2', 'fish3', 'fish4'].filter((f) => f !== last))
        last = name
        const both = z.tension > 0.5 && rnd.chance(z.tension * 0.6)
        // Do lado para onde há mais água, senão do outro
        const down = this.surface(x) - y > y - SEA ? 1 : -1
        for (const side of both ? [down, -down] : [rnd.chance(0.75) ? down : -down]) {
          const fish = side === down ? name : rnd.pick(['fish2', 'fish4', 'fish3'])
          const box = ENEMIES[fish].box
          const path = { fish1: 'level', fish2: 'sway', fish3: 'wave', fish4: 'bob' }[fish]
          const room = z.room + 6 + (path === 'wave' ? 7 : 3) + rnd.range(0, mix(26, 6, z.tension))
          const at = side > 0 ? y + room - box[1] : y - room - box[3]
          if (at + ENEMIES[fish].art[1] > SEA + 4) this.enemy(fish, x, at, path)
        }
        if (grapes && z.to - x > 70) this.swimLine(leg, x + 24, z.to, rnd)
        grapes = false
      }
    }
    // Corais no fundo, onde não tapam o canal nem o caminho dos peixes
    const fish = this.things.filter((t) => t.type === 'enemy' && t.x > leg.from * TILE)
    let x = (leg.from + 9) * TILE
    const end = this.levels.length * TILE - 90 * v
    while (x < end) {
      x += rnd.range(34, 110)
      x = Math.round(x / 8) * 8
      const y = this.surface(x)
      const i = Math.floor(x / TILE)
      if (this.surface(x - 14) !== y || this.surface(x + 14) !== y || i >= this.levels.length) continue
      const kind = rnd.int(0, 3)
      const top = y + 3 + OBSTACLES.ocean[kind][1]
      const zone = leg.zones.find((z) => x < z.to)
      const room = zone ? zone.room : 38
      if ([-30, 0, 30].some((dx) => top < this.laneAt(leg, x + dx) + room + 6)) continue
      const hit = fish.some((e) => {
        const art = ENEMIES[e.name].art
        if (Math.abs(e.x - x) > 420) return false
        for (let ahead = 540; ahead > -130; ahead -= 6) {
          const at = enemyAt(e, e.x - ahead)
          if (at.x > e.x - ahead + 520) continue
          if (at.x + art[2] > x - 14 && at.x + art[0] < x + 14 && at.y + art[3] > top - 6) return true
        }
        return false
      })
      if (!hit) this.obstacle('ocean', x, y, kind)
    }
  }

  swimLine(leg, a, b, rnd) {
    const k = Math.min(rnd.int(3, 5), Math.floor((b - a) / 24))
    for (let i = 0; i < k; i++) {
      const g = { type: 'grape', x: a + i * 24, y: this.laneAt(leg, a + i * 24) }
      if (this.roomFor(g)) this.things.push(g)
    }
  }

  // ---------- Desenho do chão ----------

  // Manchas e enfeites sem perigo
  decorate(leg, rnd) {
    for (let i = leg.from; i < this.levels.length;) {
      const on = rnd.chance(0.4)
      const k = rnd.int(1, on ? 4 : 5)
      for (let j = 0; j < k && i < this.levels.length; j++, i++) this.stains[i] = on && this.levels[i] !== null
    }
    const count = leg.world === 'desert' ? 2 : 4
    for (let i = leg.from + 1; i < this.levels.length - 1; i++) {
      const level = this.levels[i]
      if (level === null || this.stains[i] || this.levels[i - 1] !== level || this.levels[i + 1] !== level || !rnd.chance(0.3)) continue
      const x = i * TILE + rnd.int(8, 24)
      if (this.near(x, 24).some((t) => t.type === 'obstacle')) continue
      this.things.push({ type: 'decor', world: leg.world, kind: rnd.int(0, count - 1), x, y: this.surface(x) - rnd.int(0, 4) })
    }
  }

  // A peça de cada bloco. Cada metade olha para o seu vizinho, e os dois já existem.
  piece(i) {
    const level = this.level(i)
    if (level === null || level === undefined) return null
    const leg = this.legAt(i * TILE)
    const half = (j) => {
      const same = this.legAt(j * TILE) === leg || j < 0
      const other = same ? this.level(j) : null
      if (!same && leg.sea) return ['flat', this.stains[i] ? 'end' : ''] // encostado à parede de terra
      if (other === null || other === undefined) return ['cliff', this.stains[i] ? 'end' : '']
      if (other < level) return ['step', this.stains[i] ? 'end' : '']
      return ['flat', !this.stains[i] ? '' : other === level && this.stains[j] ? 'in' : 'end']
    }
    return { world: leg.world, level, left: half(i - 1), right: half(i + 1) }
  }
}

// Onde está um inimigo quando a Julia vai em x. Só depende disso: joga-se sempre o mesmo percurso.
function enemyAt(e, x) {
  const { ratio } = ENEMIES[e.name]
  const ahead = e.x - x
  const at = { x: e.x + ratio * ahead, y: e.y }
  const off = ratio * ahead
  if (e.path === 'dive') at.y -= off > 30 ? Math.min(80, (off - 30) * 0.42) : off < -16 ? (-16 - off) * 0.5 : 0
  else if (e.path === 'wave') at.y += 15 * Math.sin(ahead / 70)
  else if (e.path === 'sway') at.y += 6 * Math.sin(ahead / 45)
  else if (e.path === 'bob') at.y += 4 * Math.sin(ahead / 60)
  return at
}

// ---------- A Julia ----------

function newJulia() {
  return { x: JULIA_X, y: GROUND - 17, vy: 0, state: 'run', ground: true, coyote: 0, buffer: 0, bubble: 0, lift: null, dead: '' }
}

// Um passo. scroll já avançou v neste passo. input: { up, down } carregados; { jump, drop } acabados de carregar.
// Devolve o que aconteceu: 'jump', 'land', 'splash', 'leap', 'bounce' ou ''.
function stepJulia(course, j, scroll, v, input, room = 0) {
  let what = ''
  const x = scroll + j.x
  const leg = course.legAt(x)
  if (input.jump) j.buffer = BUFFER
  else if (j.buffer > 0) j.buffer--
  if (j.bubble > 0) j.bubble--

  if (j.state === 'swim' || j.state === 'lift') {
    j.x = mix(j.x, JULIA_X, 0.05)
    const edge = course.legs[leg.n + 1] ? course.legs[leg.n + 1].from * TILE : Infinity
    const jumpAt = edge - 14 - 11 * v
    if (j.state === 'swim' && x > edge - 80 * v) {
      j.state = 'lift'
      j.lift = { x, y: j.y, to: jumpAt }
    }
    if (j.state === 'lift') {
      const before = j.y
      j.y = mix(j.lift.y, SEA - 3, smooth((x - j.lift.x) / (j.lift.to - j.lift.x)))
      j.vy = j.y - before
      if (x >= jumpAt) { j.state = 'jump'; j.vy = -5.25; j.y += j.vy; j.ground = false; j.coyote = 0; j.buffer = 0; what = 'leap' }
      return what
    }
    const want = ((input.down ? 1 : 0) - (input.up ? 1 : 0)) * SWIM + GRAVITY / 2
    j.vy += (want - j.vy) * 0.35
    j.y += j.vy
    if (j.y < SEA + 12) { j.y = SEA + 12; j.vy = Math.max(0, j.vy) }
    const floor = course.highest(Math.max(x - 9, leg.from * TILE), x + 28)
    // Um degrau no fundo do mar empurra para cima em vez de travar
    if (floor !== null && j.y > floor - 10) { j.y = Math.max(floor - 10, j.y - 4 - Math.max(0, j.vy)); j.vy = Math.min(0, j.vy) }
    return what
  }

  // Terra
  const feet = j.y + 17
  if (j.ground) {
    const s = course.highest(x - 9, x + 9)
    if (s === null || s > feet + 0.5) { j.ground = false; j.coyote = COYOTE; j.state = 'jump' }
  } else if (j.coyote > 0) j.coyote--
  if (!j.ground) j.vy += GRAVITY
  if (input.drop && !j.ground && !(leg.sea)) j.vy = Math.max(j.vy, JUMP)
  if (j.buffer > 0 && (j.ground || j.coyote > 0)) {
    j.vy = -JUMP
    j.ground = false
    j.coyote = 0
    j.buffer = 0
    j.state = 'jump'
    what = 'jump'
  }
  // Encostada a um degrau fica para trás, mas ainda pode saltar
  const wall = course.surface(x + 14)
  if (!leg.sea && wall !== null && !course.legAt(x + 14).sea && wall < j.y + 17 - 5) j.x -= v
  else j.x = Math.min(mix(j.x, JULIA_X, 0.05), j.x + 1.2) // volta ao lugar devagar

  if (!j.ground) {
    j.y += j.vy
    if (leg.sea && j.y >= SEA) {
      j.state = 'swim'
      j.vy = Math.min(j.vy, 5)
      return 'splash'
    }
    if (j.vy >= 0 && !leg.sea) {
      // Pousa no chão que tinha por baixo; perdoa até 5 pixels numa esquina
      for (const dx of [-9, 9]) {
        const s = course.surface(x + dx)
        if (s === null || course.legAt(x + dx).sea) continue
        if (feet <= s + 5 && j.y + 17 >= s) {
          j.y = s - 17
          j.vy = 0
          j.ground = true
          j.state = 'run'
          what = 'land'
          break
        }
      }
    }
    if (!j.ground && !leg.sea && j.y > SEA - 14) {
      if (j.bubble) { j.vy = -6.6; j.y = SEA - 14; what = 'bounce' } else if (j.y > SEA + 30) j.dead = 'hole'
    }
  }
  if (j.x < -20 - room) j.dead = 'step'
  return what
}

// O que a Julia está a tocar
function touching(course, j, scroll, margin = 0) {
  const x = scroll + j.x
  const body = j.state === 'swim' || j.state === 'lift' ? BODY.swim : BODY.land
  const l = x + body[0] - margin
  const r = x + body[2] + margin
  const t = j.y + body[1] - margin
  const b = j.y + body[3] + margin
  const out = []
  const list = course.things
  for (let i = firstAt(list, x - 60); i < list.length && list[i].x < x + 60; i++) {
    const o = list[i]
    if (o.gone || o.type === 'decor') continue
    let box = GRAPE
    let at = o
    if (o.type === 'obstacle') { box = OBSTACLES[o.world][o.kind]; at = { x: o.x, y: o.y + 3 } }
    if (o.type === 'enemy') { box = ENEMIES[o.name].box; at = enemyAt(o, scroll + JULIA_X) }
    if (r > at.x + box[0] && l < at.x + box[2] && b > at.y + box[1] && t < at.y + box[3]) out.push(o)
  }
  return out
}

const GRAPE = [-11, -11, 11, 11]

// Primeira coisa a partir de x, numa lista ordenada
function firstAt(list, x) {
  let a = 0
  let b = list.length
  while (a < b) {
    const m = (a + b) >> 1
    if (list[m].x < x) a = m + 1
    else b = m
  }
  return a
}

if (typeof module !== 'undefined') {
  module.exports = { Course, stepJulia, newJulia, touching, enemyAt, firstAt, random, TILE, SEA, GROUND, STEP, JULIA_X, BODY, OBSTACLES, ENEMIES, SPEEDS, GRAPES_TO_POWER, BUBBLE_TIME, WORLDS }
}
