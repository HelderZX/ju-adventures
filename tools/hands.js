// Usa o jogo como uma pessoa, com toques e teclas verdadeiros e o relógio a correr.
//
//     node tools/hands.js
'use strict'
const path = require('path')
const { pathToFileURL } = require('url')
const { chromium } = require('playwright')
const url = pathToFileURL(path.join(__dirname, '../referencia/index.html')).href + '?semente=5'

let bad = 0
const ok = (what, yes, extra = '') => { if (!yes) bad++; console.log(yes ? '  certo ' : '  ERRADO', what, extra) }

async function start(browser, options) {
  const context = await browser.newContext(options)
  const page = await context.newPage()
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  await page.addInitScript(() => { window.buzz = 0; Navigator.prototype.vibrate = () => { window.buzz++; return true } })
  await page.goto(url)
  await page.waitForFunction(() => frame > 5)
  const get = (f) => page.evaluate(f)
  // Centro de um botão do menu, em pixels do ecrã
  const spot = (name) => page.evaluate((n) => {
    const [x, y] = BUTTONS[n].at(), s = ATLAS['button_' + BUTTONS[n].art()], r = canvas.getBoundingClientRect()
    return [r.left + (x + s.w / 2) * zoom, r.top + (y + s.h / 2) * zoom]
  }, name)
  return { context, page, errors, get, spot, wait: (ms) => page.waitForTimeout(ms) }
}

async function phone(browser) {
  console.log('Toque, 915x412')
  const { context, page, errors, get, spot, wait } = await start(browser, { viewport: { width: 915, height: 412 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2.6 })
  const cdp = await context.newCDPSession(page)
  const touch = (type, points) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: points.map(([x, y], id) => ({ x, y, id })) })
  const tap = async (name) => { const [x, y] = await spot(name); await page.touchscreen.tap(x, y) }
  const [x, y] = await spot('play')
  await touch('touchStart', [[x, y]])
  await wait(60)
  ok('"Jogar" afunda ao tocar', await get(() => [...fingers.values()].includes('play')))
  await touch('touchEnd', [])
  await wait(900)
  ok('"Jogar" começa a partida', await get(() => room === 'game' && !game.dead))
  ok('vibra ao tocar', await get(() => window.buzz > 0))
  ok('o som liga com o primeiro toque', await get(() => audio && audio.state === 'running'))
  await touch('touchStart', [[700, 200]])
  await wait(90)
  ok('metade direita salta', await get(() => game.j.vy < 0 && !game.j.ground))
  await touch('touchStart', [[700, 200], [120, 200]])
  await wait(70)
  ok('metade esquerda desce, com o outro dedo no ecrã', await get(() => game.j.vy > 0 || game.j.ground))
  await touch('touchEnd', [])

  await tap('pause')
  await wait(250)
  ok('botão de pausa pára', await get(() => game.paused))
  const s0 = await get(() => game.scroll)
  await wait(200)
  ok('nada anda em pausa', s0 === await get(() => game.scroll))
  await tap('sound2'); await wait(200)
  ok('som desligado', await get(() => !save.sound && audio.state !== 'running'))
  await tap('shake2'); await wait(200)
  ok('vibração desligada', await get(() => !save.shake))
  await tap('shake2'); await wait(200)
  await tap('resume'); await wait(300)
  ok('contagem antes de continuar', await get(() => !game.paused && game.resume > 0))
  await wait(1300)
  ok('continua', await get((s) => game.resume === 0) && s0 < await get(() => game.scroll))

  // Dentro de água, com o dedo carregado
  await get(() => {
    const l = game.course.legs[1] || (game.course.extend(9000), game.course.legs[1])
    game.scroll = l.from * 32 + 300; game.j.state = 'swim'; game.j.y = 330; game.j.vy = 0; game.j.ground = false
    game.course.things.length = 0; game.dead = 0
  })
  await touch('touchStart', [[800, 330]]); await wait(400)
  const up = await get(() => game.j.y)
  ok('carregar à direita sobe', up < 325, up)
  await touch('touchEnd', []); await touch('touchStart', [[100, 330]]); await wait(450)
  ok('carregar à esquerda desce', await get(() => game.j.y) > up)
  await touch('touchEnd', [])
  await get(() => { game.power = 10 })
  await wait(60)
  const bubble = await get(() => { const [a, b] = TOUCH.bubble.at(); const r = canvas.getBoundingClientRect(); return [r.left + (a + 28) * zoom, r.top + (b + 28) * zoom] })
  await page.touchscreen.tap(...bubble); await wait(90)
  ok('botão da bolha liga a bolha e esvazia a barra', await get(() => game.j.bubble > 0 && game.power === 0))
  await get(() => { game.power = 9; game.j.bubble = 0 }); await wait(60)
  await page.touchscreen.tap(...bubble); await wait(90)
  ok('com 9 uvas a bolha não liga', await get(() => game.j.bubble === 0))

  await get(() => window.dispatchEvent(new Event('blur'))); await wait(100)
  ok('ao sair da janela fica em pausa', await get(() => game.paused))
  ok('"voltar" do Android em pausa vai ao menu', await get(() => window.back()))
  await wait(800)
  ok('está no menu', await get(() => room === 'home'))
  ok('"voltar" no menu sai da app', !(await get(() => window.back())))

  // Morte, recorde e recarregar
  await tap('play'); await wait(900)
  await page.waitForFunction(() => game.dead && isOver(), null, { timeout: 40000 })
  await wait(300)
  const record = await get(() => save.record)
  ok('sem tocar perde-se e aparece o fim, com recorde', record > 0, record)
  await tap('again'); await wait(900)
  ok('"Jogar outra vez" recomeça', await get(() => room === 'game' && !game.dead && game.scroll < 200))
  await page.reload(); await page.waitForFunction(() => frame > 5)
  ok('o recorde e o som ficam guardados', await get(() => save.record) === record && await get(() => save.sound === false))
  await page.setViewportSize({ width: 412, height: 915 }); await wait(200)
  ok('ao alto pede para rodar', await get(() => upright))
  ok('sem erros', !errors.length, errors.join())
  await context.close()
}

async function desk(browser) {
  console.log('Teclado, 1280x720')
  const { context, page, errors, get, wait } = await start(browser, { viewport: { width: 1280, height: 720 } })
  const k = page.keyboard
  await k.press('Enter'); await wait(900)
  ok('Enter começa', await get(() => room === 'game'))
  await k.press('Space'); await wait(90)
  ok('Espaço salta', await get(() => game.j.vy < 0))
  await k.press('ArrowDown'); await wait(50)
  ok('Seta para baixo desce', await get(() => game.j.vy > 0 || game.j.ground))
  await wait(300)
  await get(() => { game.power = 10 }); await k.press('e'); await wait(60)
  ok('E usa a bolha', await get(() => game.j.bubble > 0))
  await k.press('p'); await wait(80)
  ok('P pára', await get(() => game.paused))
  await k.press('Space'); await wait(1600)
  ok('Espaço continua', await get(() => !game.paused && !game.resume))
  await k.press('m'); await wait(80)
  ok('M desliga o som', await get(() => !save.sound))
  await get(() => { game.j.bubble = 0 })
  await page.waitForFunction(() => isOver(), null, { timeout: 40000 }); await wait(200)
  await k.press('r'); await wait(900)
  ok('R recomeça', await get(() => !game.dead))
  await page.setViewportSize({ width: 1000, height: 700 }); await wait(200)
  ok('mudar o tamanho da janela não estraga a partida', await get(() => !game.dead && viewW >= 412))
  ok('sem erros', !errors.length, errors.join())
  await context.close()
}

;(async () => {
  const browser = await chromium.launch({ args: ['--autoplay-policy=user-gesture-required'] })
  await phone(browser)
  await desk(browser)
  await browser.close()
  console.log(bad ? bad + ' erradas' : 'Tudo certo')
  process.exit(bad ? 1 : 0)
})()
