// Confirma que o jogo em GameMaker faz o mesmo que a versão web, que é a que tem a prova de passagem.
//
//     node tools/prova.js percursos <primeira semente> <quantas> <mundos> <ficheiro>
//         o mesmo resumo de cada percurso que o jogo escreve com JA_TEST=percursos
//     node tools/prova.js guiao <semente> <pasta de dados do jogo>
//         o guião de uma partida inteira (toques e fotografias), para o JA_TEST=fotos
//     node tools/prova.js web <guião> <pasta> <largura> <altura> <toque 0|1> <semente>
//         a versão web a seguir o mesmo guião: as mesmas fotografias e o mesmo rasto
//     node tools/prova.js browser <pasta do jogo exportado> <pasta> <largura> <altura> [JA_...=valor ...] [guião]
//         o jogo que o GameMaker exporta para browser, em modo de teste: guarda o que ele escreve e
//         fotografa a página em cada ecrã do guião
//
// As imagens e os rastos comparam-se depois com tools/compara.py.
'use strict'
const fs = require('fs')
const path = require('path')
const G = require('../referencia/course.js')
const { Course, TILE, JULIA_X, GRAPES_TO_POWER } = G
const { passable } = require('./check.js')

const KINDS = { flat: 0, flatin: 1, flatend: 2, step: 3, stepend: 4, cliff: 5, cliffend: 6 }
const TYPES = ['obstacle', 'enemy', 'grape', 'decor']
const NAMES = ['pidgeon', 'fish1', 'fish2', 'fish3', 'fish4']
const hash = (h, v) => (h * 31 + v) % 4294967291

function build(seed, legs) {
  const course = new Course(seed)
  while (course.legs.length <= legs) course.addLeg()
  course.extend(course.legs[legs].from * TILE + 900)
  return course
}

function summary(seed, legs) {
  const c = build(seed, legs)
  let h = 7
  for (let i = 0; i < c.levels.length; i++) {
    const p = c.piece(i)
    h = hash(h, (c.levels[i] === null ? -1 : c.levels[i]) + 2)
    h = hash(h, c.stains[i] ? 1 : 0)
    h = hash(h, p ? 1 + p.level * 49 + KINDS[p.left.join('')] * 7 + KINDS[p.right.join('')] : 0)
    if (i % 9 === 0) h = hash(h, Math.floor(c.speed(i * TILE + 5) * 100000))
  }
  for (const t of c.things) {
    h = hash(h, TYPES.indexOf(t.type))
    h = hash(h, Math.floor(t.x * 100))
    h = hash(h, Math.floor(t.y * 100) + 100000)
    if (t.type === 'enemy') {
      h = hash(h, NAMES.indexOf(t.name))
      h = hash(h, t.path.length)
    } else if (t.type !== 'grape') h = hash(h, t.kind)
  }
  for (const leg of c.legs) {
    h = hash(h, leg.from)
    for (const [x, y] of leg.lane || []) {
      h = hash(h, Math.floor(x * 100))
      h = hash(h, Math.floor(y * 100))
    }
  }
  return `${seed} ${c.levels.length} ${c.things.length} ${h}`
}

// Uma partida que passa pelos quatro mundos e acaba no quinto, quando os toques se acabam
function script(seed) {
  const legs = 4
  const { acts, ok } = passable(build(seed, legs), legs, 0, true)
  if (!ok) throw new Error('percurso sem passagem')
  // Em que passo começa cada mundo e em que passo a barra das uvas fica cheia
  const c = build(seed, legs)
  const j = G.newJulia()
  const starts = {}
  let scroll = 0
  let grapes = 0
  let full = 0
  acts.forEach((a, n) => {
    const v = c.speed(scroll + JULIA_X)
    scroll += v
    G.stepJulia(c, j, scroll, v, a)
    const leg = c.legAt(scroll + j.x)
    if (!(leg.n in starts)) starts[leg.n] = n + 1
    for (const t of G.touching(c, j, scroll)) {
      if (t.type !== 'grape') continue
      t.gone = true
      if (++grapes === GRAPES_TO_POWER) full = n + 1
    }
  })
  const pause = starts[1] - 200
  const at = [
    [45, 'foto deserto'], [330, 'foto deserto2'],
    [pause, 'pausa 1', 't 3 foto pausa', 't 1 botao resume', 't 30 foto contagem'],
    [starts[1] - 25, 'foto margem'], [starts[1] + 22, 'foto mergulho'], [starts[1] + 300, 'foto oceano'], [starts[1] + 700, 'foto oceano2'],
    [starts[2] - 130, 'foto parede'], [starts[2] - 40, 'foto saida'], [starts[2] + 40, 'foto floresta'], [starts[2] + 600, 'foto floresta2'],
    [starts[3] + 500, 'foto oceano3'], [starts[4] + 60, 'foto deserto3'],
  ]
  if (full && full + 31 < acts.length) at.push([full + 2, 'foto barra'], [full + 30, 'foto especial'], [full + 70, 'foto especial2'], [full + 71, 'bolha x'], [full + 100, 'foto bolha'], [full + 470, 'foto bolha2'])
  at.sort((a, b) => a[0] - b[0])
  const lines = ['t 20 foto inicio', 't 1 botao play', 't 14 foto fecho']
  for (const [s, first, ...rest] of at) lines.push(`s ${s} ${first}`, ...rest)
  lines.push('fin 1 foto morte', 'fin 16 foto queda', 'fin 60 foto contas', 'fin 110 foto fim', 't 1 botao home', 't 14 foto fecho2', 't 40 foto inicio2', 't 1 fim x')
  const bits = acts.map((a) => String.fromCharCode(48 + (a.up ? 1 : 0) + (a.down ? 2 : 0) + (a.jump ? 4 : 0) + (a.drop ? 8 : 0))).join('')
  return { text: bits + '\n' + lines.join('\n') + '\n', starts, full, steps: acts.length }
}

// A versão web a seguir o guião, com o mesmo sorteio fixo do jogo em GameMaker
async function web(file, out, w, h, touch, seed) {
  let chromium
  try { ({ chromium } = require('playwright')) } catch { ({ chromium } = require('playwright-core')) }
  const [inputs, ...lines] = fs.readFileSync(file, 'utf8').split('\n').filter(Boolean)
  const browser = await chromium.launch({ channel: 'chrome' })
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 })
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  // Servido por http: de um ficheiro aberto diretamente o browser não deixa ler a imagem desenhada
  const kinds = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png' }
  const server = require('http').createServer((req, res) => {
    const name = path.join(__dirname, '../referencia', path.basename(req.url.split('?')[0]) || 'index.html')
    if (!fs.existsSync(name)) { res.writeHead(404); res.end(); return }
    res.writeHead(200, { 'Content-Type': kinds[path.extname(name)] || 'application/octet-stream' })
    res.end(fs.readFileSync(name))
  })
  await new Promise((done) => server.listen(0, '127.0.0.1', done))
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html?semente=${seed}`)
  await page.waitForFunction(() => sheet.complete && frame > 2)
  await page.evaluate(() => { window.requestAnimationFrame = () => 0 })
  await page.waitForTimeout(150)
  const result = await page.evaluate(({ inputs, lines, touch }) => {
    let lcg = 12345
    Math.random = () => { lcg = lcg * 16807 % 2147483647; return lcg / 2147483647 }
    touchMode = touch
    resize()
    frame = 0
    homeScroll = 0
    const shots = {}
    const trace = []
    const cmds = lines.map((l) => l.split(' '))
    let at = 0
    let since = 0
    for (let tick = 0; tick < 60000; tick++) {
      let g = game
      let line = tick + ' ' + room
      if (g) line += ' ' + [g.steps, g.scroll.toFixed(5), g.j.x.toFixed(5), g.j.y.toFixed(5), g.cam.toFixed(5), g.dead, g.end, g.grapes, g.power, g.j.bubble, g.bits.length].join(' ')
      trace.push(line)
      while (at < cmds.length) {
        const [kind, value, action, arg] = cmds[at]
        const ready = kind === 't' ? since >= +value : kind === 's' ? !!g && g.steps >= +value : !!g && g.end >= +value
        if (!ready) break
        since = 0
        at++
        if (action === 'foto') { render(); shots[arg] = page.toDataURL() }
        if (action === 'botao') pending = { name: arg, left: 5 }
        if (action === 'pausa') setPause(arg === '1')
        if (action === 'bolha') press('bubble')
        if (action === 'fim') return { shots, trace, view: [viewW, viewH] }
        g = game
      }
      since++
      if (playing()) {
        const bits = g.steps < inputs.length ? inputs.charCodeAt(g.steps) - 48 : 0
        keys.up = !!(bits & 1)
        keys.down = !!(bits & 2)
        if (bits & 4) g.jump = true
        if (bits & 8) g.drop = true
      }
      step()
    }
    return { shots, trace, view: [viewW, viewH], late: true }
  }, { inputs, lines, touch })
  fs.mkdirSync(out, { recursive: true })
  for (const [name, url] of Object.entries(result.shots)) fs.writeFileSync(path.join(out, `teste_${name}.png`), Buffer.from(url.split(',')[1], 'base64'))
  fs.writeFileSync(path.join(out, 'teste_rasto.txt'), result.trace.join('\n') + '\n')
  console.log(`web ${w}x${h}: vista ${result.view.join('x')}, ${Object.keys(result.shots).length} imagens, ${result.trace.length} passos`, result.late ? 'NÃO CHEGOU AO FIM' : '', errors.length ? errors : '')
  await browser.close()
  server.close()
}

// O jogo exportado pelo GameMaker para browser. O modo de teste vai num ficheiro posto ao lado do jogo
async function exported(folder, out, w, h, rest) {
  let chromium
  try { ({ chromium } = require('playwright')) } catch { ({ chromium } = require('playwright-core')) }
  const vars = rest.filter((a) => a.includes('='))
  const script = rest.find((a) => !a.includes('='))
  const extra = ['teste_modo.txt', 'teste_guiao.txt'].map((name) => path.join(folder, 'html5game', name))
  const clean = () => extra.forEach((name) => fs.rmSync(name, { force: true }))
  clean()
  fs.writeFileSync(extra[0], vars.join('\n') + '\n')
  if (script) fs.copyFileSync(script, extra[1])
  const kinds = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.txt': 'text/plain' }
  const server = require('http').createServer((req, res) => {
    const name = path.join(folder, decodeURIComponent(req.url.split('?')[0]))
    if (!fs.existsSync(name) || fs.statSync(name).isDirectory()) { res.writeHead(404); res.end(); return }
    res.writeHead(200, { 'Content-Type': kinds[path.extname(name)] || 'application/octet-stream' })
    res.end(fs.readFileSync(name))
  })
  await new Promise((done) => server.listen(0, '127.0.0.1', done))
  const browser = await chromium.launch({ channel: 'chrome' })
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 })
  fs.mkdirSync(out, { recursive: true })
  const errors = []
  const shots = []
  let ended = false
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => {
    const text = m.text()
    if (text.includes('###game_end###')) ended = true
    if (text.includes('Unhandled Exception')) errors.push(text.slice(0, 600))
    // O jogo fica parado uns instantes em cada ecrã do guião, à espera desta fotografia
    if (text.startsWith('JA_FOTO ')) shots.push(page.waitForTimeout(120).then(() => page.screenshot({ path: path.join(out, `teste_${text.slice(8).trim()}.png`) })))
  })
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`)
  const limit = Date.now() + 45 * 60000
  while (!ended && !errors.length && Date.now() < limit) await page.waitForTimeout(250)
  await Promise.all(shots)
  const stored = await page.evaluate(() => Object.keys(localStorage).map((key) => [key, localStorage.getItem(key)]))
  const files = []
  for (const [key, text] of stored) {
    const name = (key.match(/teste_\w+\.txt$/) || [])[0]
    if (name) { fs.writeFileSync(path.join(out, name), text); files.push(name) }
  }
  console.log(`browser ${w}x${h}: ${shots.length} imagens, ficheiros ${files.join(' ')}`, ended ? '' : 'NÃO CHEGOU AO FIM', errors.length ? errors : '')
  await browser.close()
  server.close()
  clean()
}

const [,, what, ...args] = process.argv
if (what === 'percursos') {
  const [from, count, legs, file] = args
  const out = []
  for (let seed = +from; seed < +from + +count; seed++) out.push(summary(seed, +legs))
  fs.writeFileSync(file, out.join('\n') + '\n')
} else if (what === 'guiao') {
  const made = script(+args[0])
  fs.mkdirSync(args[1], { recursive: true })
  fs.writeFileSync(path.join(args[1], 'teste_guiao.txt'), made.text)
  console.log(`guião: ${made.steps} passos, mundos a começar em`, made.starts, `barra cheia no passo ${made.full}`)
} else if (what === 'web') {
  web(args[0], args[1], +args[2], +args[3], args[4] === '1', +args[5])
} else if (what === 'browser') {
  exported(path.resolve(args[0]), args[1], +args[2], +args[3], args.slice(4))
} else console.log('percursos | guiao | web | browser')
