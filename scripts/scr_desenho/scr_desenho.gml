// O desenho dos ecrãs. Tudo se desenha primeiro numa folha de pixels do tamanho original (232 de
// altura) e só depois se amplia, para nunca haver pixels de tamanhos diferentes.

function ja_draw(name, i, px, py) {
	var a = global.art[$ name];
	draw_sprite_ext(a.spr, clamp(floor(i), 0, a.n - 1), ja_round(px) + a.ox + global.sx, ja_round(py) + a.oy + global.sy, 1, 1, 0, c_white, global.alpha);
}

// Um pedaço de um desenho, esticado se for preciso
function ja_part(name, sx, sy, w, h, px, py, dw, dh) {
	draw_sprite_part_ext(global.art[$ name].spr, 0, sx, sy, w, h, ja_round(px) + global.sx, ja_round(py) + global.sy, dw / w, dh / h, c_white, global.alpha);
}

// A cor vem escrita como na web (0xRRGGBB)
function ja_rect(px, py, w, h, color, alpha = 1) {
	draw_sprite_ext(spr_pixel, 0, ja_round(px) + global.sx, ja_round(py) + global.sy, w, h, 0, ja_rgb(color), alpha);
}

// Só se desenha entre estas colunas e a partir desta linha
function ja_clip(a, b, top) {
	a = clamp(a + global.sx, 0, VW);
	b = clamp(b + global.sx, 0, VW);
	top = clamp(top + global.sy, 0, VH);
	var k = global.fine;
	gpu_set_scissor(a * k, top * k, max(0, b - a) * k, (VH - top) * k);
}

function ja_clip_off() {
	gpu_set_scissor(0, 0, VW * global.fine, VH * global.fine);
}

function ja_text_width(s, big) {
	var w = 0;
	var count = string_length(s);
	for (var i = 1; i <= count; i++) {
		var ch = string_char_at(s, i);
		w += ch == " " ? 4 : ja_letter(ch)[1] + 1;
	}
	return (w - 1) * (big ? 2 : 1);
}

// py é o topo das maiúsculas; align: 0 à esquerda, 0.5 ao centro, 1 à direita
function ja_text(s, px, py, font = "white", align = 0) {
	s = string(s);
	var big = font == "big";
	var k = big ? 2 : 1;
	var art_name = "font_" + font;
	px = ja_round(px - ja_text_width(s, big) * align);
	var count = string_length(s);
	for (var i = 1; i <= count; i++) {
		var ch = string_char_at(s, i);
		if (ch == " ") { px += 4 * k; continue; }
		var letter = ja_letter(ch);
		ja_draw(art_name, letter[0], px - 1, py - 1 - 2 * k);
		px += (letter[1] + 1) * k;
	}
}

// Repete uma camada na horizontal
function ja_strip(name, scroll, py, i = 0) {
	var w = global.art[$ name].w;
	for (var px = -(floor(scroll) mod w); px < VW; px += w) ja_draw(name, i, px, py);
}

// As camadas de trás descem mais devagar do que o chão quando a câmara mergulha
function ja_sky_y(slow, top, cam) {
	return ja_round(-(cam - top) * slow) - top;
}

function ja_sky(world, scroll, top, cam) {
	if (world == "desert") {
		ja_rect(0, 0, VW, VH, 0x378688);
		ja_strip("bg2_back", scroll * 0.03, ja_sky_y(0.5, top, cam));
		ja_strip("bg2_cover", scroll * 0.06 + global.frame * 0.05, ja_sky_y(0.5, top, cam) + top);
		ja_strip("bg2_1", scroll * 0.1, ja_sky_y(0.65, top, cam));
		ja_strip("bg2", scroll * 0.2, ja_sky_y(0.8, top, cam));
	} else {
		ja_rect(0, 0, VW, VH, 0x1d4a4c);
		ja_strip("forest_back", scroll * 0.03, ja_sky_y(0.5, top, cam));
		ja_strip("forest_far", scroll * 0.1, ja_sky_y(0.6, top, cam));
		// Os troncos continuam para cima em ecrãs altos
		var m = ja_sky_y(0.72, top, cam);
		var w = global.art.forest_mid.w;
		if (m > 0) for (var px = -(floor(scroll * 0.22) mod w); px < VW; px += w) ja_part("forest_mid", 0, 0, w, 1, px, 0, w, m);
		ja_strip("forest_mid", scroll * 0.22, m);
		ja_strip("forest_rays", scroll * 0.05, ja_sky_y(0.5, top, cam));
		ja_strip("forest_near", scroll * 0.4, ja_sky_y(0.85, top, cam));
		ja_strip("forest_cover", scroll * 0.32, ja_sky_y(0.6, top, cam) + top);
	}
}

// O fundo do mar, entre as colunas a e b
function ja_sea(scroll, py, a, b) {
	if (py >= VH) return;
	ja_clip(a, b, py);
	ja_strip("bg3_back", scroll * 0.03, py);
	var over = VH - py - VIEW_H;
	ja_draw("bg3_shine1", (global.frame / 6) mod 20, VW - 330, py);
	ja_strip("bg3_1", scroll * 0.12, py);
	ja_strip("bg3", scroll * 0.28, py);
	if (over > 0) ja_rect(0, py + VIEW_H, VW, over, 0x00396d);
	var up = floor(global.frame * 0.35) mod VIEW_H;
	ja_strip("bg3_bubbles", scroll * 0.6, py - up);
	ja_strip("bg3_bubbles", scroll * 0.6, py - up + VIEW_H);
}

function ja_ground(c, left, cam) {
	var h = global.art.ground_desert_l.h;
	var lx = floor(left);
	var ly = floor(cam);
	for (var i = floor(left / TILE) - 1; i * TILE < left + VW + TILE; i++) {
		if (ja_piece(c, i) == undefined) ja_pit(c, i, i * TILE - lx, cam);
	}
	ja_shore(c, left, cam, true);
	for (var i = floor(left / TILE); i * TILE < left + VW; i++) {
		var p = ja_piece(c, i);
		var px = i * TILE - lx;
		if (p == undefined) continue;
		var base = (p.world == "ocean" ? SEA : 0) - ly;
		var py = base + VIEW_H - h;
		for (var side = 0; side < 2; side++) {
			var half = side == 0 ? p.l : p.r;
			var s = side == 0 ? "_l" : "_r";
			var dx = side * 16;
			if (py < VH && py + h > 0) ja_draw("ground_" + p.world + s, p.level * 7 + half, px + dx, py);
			// Só num buraco pequeno ou ao pé da água há parede à vista mais abaixo
			for (var d = base + VIEW_H; d < VH; d += 64) if (d > -64) ja_draw("deep_" + p.world + s, half >= 5 ? 1 : 0, px + dx, d);
		}
		// Pedras, ossos e raízes enterrados, sempre nos mesmos sítios
		if (p.world != "ocean" && base + VIEW_H < VH && p.l < 5 && p.r < 5) {
			for (var k = 0; k < 10; k++) {
				var h2 = ja_imul(ja_u32(i * 31 + k * 17 + 7), 2654435761);
				if (h2 mod 100 < 34) {
					ja_draw("buried_" + p.world + string(floor(h2 / 256) mod 4), 0, px + 2 + floor(h2 / 4096) mod 14, base + VIEW_H + 6 + k * 24 + floor(h2 / 262144) mod 8);
				}
			}
		}
	}
	ja_shore(c, left, cam, false);
}

// Onde o fundo do mar chega à parede de terra. Por trás do chão (behind), o fundo continua três pixels para
// dentro da parede, que tem o contorno recortado e deixava ver o cenário numa fresta de alto a baixo. Por cima,
// a areia amontoa-se contra a parede em vez de acabar num corte.
function ja_shore(c, left, cam, behind) {
	var lx = floor(left);
	for (var i = floor(left / TILE) - 1; i * TILE < left + VW + TILE; i++) {
		var lv = ja_level(c, i);
		if (lv < 0 || !ja_leg_at(c, i * TILE).sea) continue;
		for (var side = -1; side <= 1; side += 2) {
			if (ja_level(c, i + side) < 0 || ja_leg_at(c, (i + side) * TILE).sea) continue;
			var wall = (side > 0 ? (i + 1) * TILE : i * TILE) - lx;
			var top = SEA + GROUND - STEP * lv - 9 - floor(cam);
			if (behind) {
				var gx = side > 0 ? wall : wall - 3;
				// as cores do fundo já com o véu azul da água, que não chega a estas colunas
				ja_rect(gx, top - global.heap[0], 3, 1, 0x103138);
				ja_rect(gx, top - global.heap[0] + 1, 3, 1, 0xbfe4f2);
				ja_rect(gx, top - global.heap[0] + 2, 3, global.heap[0] + 9, 0xa7cfe1);
				ja_rect(gx, top + 11, 3, 3, 0x8fbad2);
				ja_rect(gx, top + 14, 3, 3, 0x7ba8c3);
				ja_rect(gx, top + 17, 3, VH, 0x386084);
				continue;
			}
			for (var k = 0; k < 16; k++) {
				var tall = global.heap[k];
				var hx = side > 0 ? wall - 1 - k : wall + k;
				ja_rect(hx, top - tall, 1, 1, 0x131313);
				ja_rect(hx, top - tall + 1, 1, 1, 0xe3e8f1);
				ja_rect(hx, top - tall + 2, 1, tall + 1, k mod 3 == 0 ? 0xaab6cb : 0xc7cfdd);
			}
		}
	}
}

// Um desenho ampliado k vezes à volta do centro (cx, cy)
function ja_zoom(name, i, cx, cy, k) {
	var a = global.art[$ name];
	draw_sprite_ext(a.spr, clamp(floor(i), 0, a.n - 1), ja_round(cx - a.w * k / 2) + global.sx, ja_round(cy - a.h * k / 2) + global.sy, k, k, 0, c_white, global.alpha);
}

// O botão do especial, só com a barra cheia: chega com um salto, tem lá dentro a bolha do jogo a girar à volta
// das uvas, e de segundo e meio em segundo e meio larga uma onda dourada que se desfaz. Nada pisca.
function ja_special(px, py) {
	var g = G;
	if (!ja_can_bubble()) { g.ready = -1; return; }
	// conta em passos do jogo desde que a barra encheu, para parar com ele na pausa
	if (g.ready < 0) g.ready = g.steps;
	var t = g.steps - g.ready;
	var k = t < 14 ? global.pop[t] : 1;
	var age = (t - 14) mod 90;
	if (t >= 14 && age < 36) {
		// um anel de dois pixels, linha a linha, à esquerda e à direita do centro
		var r = 27 + age * 0.33;
		var alpha = 0.9 * (1 - age / 36);
		for (var m = 0; m + 0.5 < r; m++) { // nunca além do raio: a raiz de um número negativo estragava o desenho
			var dy = m + 0.5;
			var outer = floor(sqrt(r * r - dy * dy) + 0.5);
			var inner = dy < r - 2 ? floor(sqrt((r - 2) * (r - 2) - dy * dy) + 0.5) : 0;
			if (outer <= inner) continue;
			for (var side = 0; side < 2; side++) {
				var ry = side == 0 ? py + 28 + m : py + 27 - m;
				ja_rect(px + 28 + inner, ry, outer - inner, 1, 0xffc825, alpha);
				ja_rect(px + 28 - outer, ry, outer - inner, 1, 0xffc825, alpha);
			}
		}
	}
	var f = (t div 5) mod 7;
	ja_zoom("touch_bubble", ja_held("bubble") ? 1 : 0, px + 28, py + 28, k);
	ja_zoom("bubble_colors", f, px + 28, py + 28, k);
	ja_zoom("bubble", f, px + 28, py + 28, k);
	ja_zoom("bubble_bright", f, px + 28, py + 28, k);
	ja_zoom("grape", 0, px + 28, py + 28, k);
}

// O fundo escuro de um buraco
function ja_pit(c, i, px, cam) {
	var a = i;
	var b = i;
	while (ja_level(c, a - 1) == HOLE) a--;
	while (ja_level(c, b + 1) == HOLE) b++;
	var low = min(ja_level(c, a - 1), ja_level(c, b + 1));
	var desert = ja_leg_at(c, i * TILE).world == "desert";
	var edge = desert ? 0x5d2c28 : 0x134c4c;
	var c1 = desert ? 0x4c2625 : 0x391f21;
	var c2 = desert ? 0x391f21 : 0x2a1719;
	var c3 = desert ? 0x2a1719 : 0x1f1113;
	var py = GROUND - STEP * low - floor(cam);
	// As paredes do buraco têm o contorno recortado: o escuro entra 4 pixels por baixo delas,
	// e começa logo à altura do chão, para o fundo nunca se ver por nenhuma falha
	for (var k = (i == a ? -4 : 0); k < TILE + (i == b ? 4 : 0); k += 2) {
		var side = k < 0 || k >= TILE;
		var jag = side ? 0 : global.jag[k div 2];
		// Só por baixo das paredes o escuro sobe até ao contorno do chão; a boca do buraco fica aberta
		if (side) ja_rect(px + k, py - 3, 2, jag + 5, edge);
		if (!side) ja_rect(px + k, py + jag, 2, 2, 0x131313);
		ja_rect(px + k, py + jag + 2, 2, 4, edge);
		ja_rect(px + k, py + jag + 6, 2, 7, c1);
		ja_rect(px + k, py + jag + 12, 2, 8, c2);
		ja_rect(px + k, py + jag + 18, 2, VH, c3);
	}
}

// A luz da lanterna do peixe: um clarão amarelo que respira devagar, com o miolo mais forte
function ja_lantern(cx, cy) {
	var r = 7.5 + sin(global.frame / 24) * 1.5;
	for (var ring = 0; ring < 2; ring++) {
		var rr = ring == 0 ? r : r * 0.55;
		for (var m = -floor(rr); m <= floor(rr); m++) {
			var half = floor(sqrt(rr * rr - m * m) + 0.5);
			if (half > 0) ja_rect(cx - half, cy + m, half * 2 + 1, 1, ring == 0 ? 0xffe27a : 0xfff6c4, ring == 0 ? 0.28 : 0.38);
		}
	}
}

function ja_fish(e, px, py) {
	var a = global.art[$ e.name];
	var art = e.art;
	if (e.name == "fish4") {
		// Incha quando a Julia se aproxima
		var near = abs(px - (G.off + G.j.x)) < 120;
		ja_draw("fish4", near ? 1 : 0, px + art[0], py + art[1]);
		return;
	}
	if (e.name == "fish2") ja_lantern(px + art[0] + 3, py + art[1] + 8);
	// O corpo ondula da cabeça para a cauda, em fatias
	for (var col = 0; col < a.w; col += 4) {
		var k = max(0, col / a.w - 0.3);
		var w = min(4, a.w - col);
		ja_part(e.name, col, 0, w, a.h, px + art[0] + col, py + art[1] + ja_round(sin(global.frame / 7 - col / 9) * 3 * k), w, a.h);
	}
	// a ponta da lanterna acesa, por cima do desenho
	if (e.name == "fish2") ja_rect(px + art[0] + 1, py + art[1] + 9, 3, 2, 0xfff6a8, 0.9);
}

function ja_things(c, left, cam, kind) {
	var list = c.things;
	var count = array_length(list);
	var lx = floor(left);
	var ly = floor(cam);
	var reach = kind == T_ENEMY ? 420 : 40;
	for (var i = ja_first_at(list, left - 300, count); i < count && list[i].x < left + VW + 40; i++) {
		var t = list[i];
		if (t.gone || t.type != kind) continue;
		if (t.x < left - reach) continue;
		if (kind == T_DECOR) ja_draw(t.art_name, 0, t.x - lx - 3, t.y - ly - 5);
		else if (kind == T_OBSTACLE) ja_draw(t.art_name, 0, t.x - lx - 16, t.y - ly + 3 - 26);
		else if (kind == T_GRAPE) ja_draw("grape", 0, t.x - lx - 8, t.y - ly - 8 + ja_round(sin(global.frame / 16 + t.x) * 2));
		else {
			var px = ja_enemy_x(t, G.scroll + JULIA_X) - lx;
			var py = ja_enemy_y(t, G.scroll + JULIA_X) - ly;
			if (px < -60 || px > VW + 60) continue;
			if (t.name == "pidgeon") ja_draw("pidgeon", (global.frame / 3) mod 10, px - 13, py - 9);
			else ja_fish(t, px, py);
		}
	}
}

// A Julia roda pelo centro do corpo; o GameMaker conta os ângulos ao contrário da web
function ja_julia_art(name, i, px, py, angle) {
	var a = global.art[$ name];
	draw_sprite_ext(a.spr, clamp(floor(i), 0, a.n - 1), ja_round(px) + global.sx, ja_round(py) + global.sy, 1, 1, -angle, c_white, 1);
}

function ja_julia(px, py) {
	var g = G;
	var j = g.j;
	if (g.safe > 0 && g.dead == 0 && global.frame mod 8 < 4) return;
	if (g.dead > 0) ja_julia_art(j.wet ? "player_swim" : "player_jump", j.wet ? 2 : 5, px, py, g.angle);
	else if (j.state == "swim" || j.state == "lift") ja_julia_art("player_swim", g.swim mod 10, px, py, g.angle);
	else if (j.state == "run") ja_julia_art("player_run", g.run mod 8, px, py, 0);
	else ja_julia_art("player_jump", g.jump_frame, px, py, 0);
}

function ja_bubble(px, py, back) {
	var g = G;
	var left = g.j.bubble;
	if (left == 0 || g.dead > 0) return;
	var f = g.bubble_frame mod 7;
	// Nos últimos segundos pisca, cada vez mais depressa
	if (!(left > 150 || global.frame mod (left > 60 ? 16 : 8) < (left > 60 ? 10 : 4))) return;
	if (back) {
		global.alpha = 0.6;
		ja_draw("bubble_colors", f, px - 22, py - 22);
		global.alpha = 1;
		return;
	}
	ja_draw("bubble", f, px - 22, py - 22);
	ja_draw("bubble_bright", f, px - 22, py - 22);
}

// De que lado de água se está: que mundo de terra se vê por cima
function ja_land_world(c, px) {
	var leg = ja_leg_at(c, px);
	if (!leg.sea) return leg.world;
	var middle = (leg.from + leg.to) / 2 * TILE;
	return global.worlds[(leg.n + (px < middle ? -1 : 1) + 4) mod 4];
}

// Onde há mar no ecrã, em colunas do ecrã
function ja_waters(c, left) {
	var out = [];
	var lx = floor(left);
	for (var n = ja_leg_at(c, left).n; n < array_length(c.legs); n++) {
		var leg = c.legs[n];
		if (leg.from * TILE > left + VW) break;
		if (leg.sea) array_push(out, [max(0, leg.from * TILE - lx), min(VW, leg.to * TILE - lx)]);
	}
	return out;
}

function ja_ring(px, py, big) {
	if (!big) { ja_rect(px, py, 2, 2, 0xc7cfdd); return; }
	ja_rect(px + 1, py, 2, 1, 0xc7cfdd);
	ja_rect(px + 1, py + 3, 2, 1, 0xc7cfdd);
	ja_rect(px, py + 1, 1, 2, 0xc7cfdd);
	ja_rect(px + 3, py + 1, 1, 2, 0xffffff);
}

// A superfície do mar: o desenho original da água, levado por uma onda que anda. Cada coluna sobe e desce com a
// onda, em faixas de quatro linhas, um pouco menos e um pouco mais tarde à medida que desce; as cristas levam um
// pixel de espuma e atrás de cada uma passa uma faixa de luz, um tom acima.
// Desenhar isto coluna a coluna a cada imagem pesava demasiado num telemóvel. A onda repete-se de 736 em 736
// colunas e de dois em dois segundos, por isso guarda-se em 60 imagens prontas e no jogo só se colam bocados delas.
#macro WAVE_W 736
#macro WAVE_H 24

// Só se chama fora de um recorte do ecrã: o recorte aplicava-se também à imagem que aqui se pinta
function ja_wave_image(k) {
	var img = global.waves[k];
	if (surface_exists(img)) return img;
	img = surface_create(WAVE_W, WAVE_H);
	global.waves[k] = img;
	var keep = [global.sx, global.sy, global.alpha];
	global.sx = 0;
	global.sy = 0;
	global.alpha = 1;
	var world = matrix_get(matrix_world);
	surface_set_target(img);
	matrix_set(matrix_world, matrix_build_identity());
	gpu_set_scissor(0, 0, WAVE_W, WAVE_H);
	draw_clear_alpha(c_black, 0);
	var turn = 2 * pi * (k * 2) / 120;
	// A altura da onda de meio em meio pixel; repete-se de 46 em 46
	var tab = array_create(92);
	for (var i = 0; i < 92; i++) tab[i] = 1.6 * sin(pi * i / 46 - turn) + 0.9 * sin(pi * i / 23 + 2 * turn);
	var top = 3;
	var centre = 46 * (pi / 2 + turn - 0.9) / (2 * pi);
	for (var wx = 0; wx < WAVE_W; wx++) {
		var col = wx mod 32;
		// As linhas do desenho que a luz apanha nesta coluna: quatro seguidas, de 23 em 23
		var from = (((centre - wx - 3.92) mod 46) + 46) mod 46 / 2;
		for (var n = 0; n < 6; n++) {
			var y0 = n == 0 ? -3 : n * 4 - 3;
			var y1 = n == 5 ? 19 : n * 4;
			var deep = n == 0 ? 0 : y0 + 1;
			var s0 = y0 + round(tab[(wx * 2 + deep * 3) mod 92] * (1 - deep / 50));
			var s1 = s0 + y1 - y0;
			if (s0 < 0) { y0 -= s0; s0 = 0; }
			if (s1 > 19) {
				// abaixo do desenho continua a última linha dele
				var over = min(s1 - 19, s1 - s0 + 1);
				ja_part("wave", col, 19, 1, 1, wx, top + y1 - over + 1, 1, over);
				s1 = 19;
			}
			if (s1 < s0) continue;
			ja_part("wave", col, s0, 1, s1 - s0 + 1, wx, top + y0, 1, s1 - s0 + 1);
			for (var run = from; run > -4; run -= 23) {
				var lo = max(s0, ceil(run), 2);
				var hi = min(s1, floor(run + 3.92), 18);
				if (hi >= lo) ja_part("wave_light", col, lo, 1, hi - lo + 1, wx, top + y0 + lo - s0, 1, hi - lo + 1);
			}
		}
		var h = tab[(wx * 2) mod 92];
		if (h > 1.3) ja_rect(wx, top + 1 - round(h), 1, 1, 0xffffff, 1);
	}
	surface_reset_target();
	matrix_set(matrix_world, world);
	ja_clip_off();
	global.sx = keep[0];
	global.sy = keep[1];
	global.alpha = keep[2];
	return img;
}

// Prepara uma imagem da onda que ainda falte, uma de cada vez, para estarem todas prontas antes do mar
function ja_wave_fill() {
	for (var n = 0; n < 60; n++) {
		var k = (global.wave_next + n) mod 60;
		if (!surface_exists(global.waves[k])) {
			ja_wave_image(k);
			global.wave_next = k + 1;
			return;
		}
	}
}

// A onda entre as colunas a e b do ecrã. Desenha-se atrás do chão e outra vez, igual e meio transparente, por
// cima da Julia: no ecrã é uma água só.
function ja_water(left, sea_y, a, b) {
	// A onda ocupa as 23 linhas acima do nível do mar: debaixo de água fica fora do ecrã e não se desenha
	if (sea_y < 1 || sea_y - 23 >= VH) return;
	var img = ja_wave_image((global.frame mod 120) div 2);
	var lx = floor(left);
	a = max(0, floor(a));
	b = min(VW, ceil(b));
	var px = a;
	while (px < b) {
		var from = (((px + lx) mod WAVE_W) + WAVE_W) mod WAVE_W;
		var w = min(WAVE_W - from, b - px);
		draw_surface_part_ext(img, from, 0, w, WAVE_H, px + global.sx, sea_y - 23 + global.sy, 1, 1, c_white, global.alpha);
		px += w;
	}
}

function ja_draw_game() {
	var g = G;
	var c = g.course;
	var j = g.j;
	// A vista não recua com a Julia: se recuasse, o chão parecia acelerar sempre que uma parede a empurra
	var off = g.off;
	var left = g.scroll - off;
	var cam = ja_round(g.cam);
	if (g.shake > 0) {
		global.sx = ja_round((ja_random() - 0.5) * g.shake);
		global.sy = ja_round((ja_random() - 0.5) * g.shake);
	}
	var seas = ja_waters(c, left);
	var many = array_length(seas);
	var sea_y = SEA - cam;
	if (sea_y > 0) ja_sky(ja_land_world(c, g.scroll + JULIA_X), g.scroll + 500, ja_land_top(), cam);
	// A imagem da onda desta vez fica pronta antes de haver recortes
	if (many > 0 && sea_y >= 1 && sea_y - 23 < VH) ja_wave_image((global.frame mod 120) div 2);
	for (var i = 0; i < many; i++) {
		ja_clip(seas[i][0] - 4, seas[i][1] + 4, 0);
		if (sea_y > -20) ja_water(left, sea_y, seas[i][0] - 4, seas[i][1] + 4);
		ja_sea(g.scroll, sea_y, seas[i][0] - 4, seas[i][1] + 4);
		ja_clip_off();
	}
	ja_ground(c, left, cam);
	// Só o cenário fica azulado: a Julia, os obstáculos e os peixes veem-se com as cores deles
	if (sea_y < VH) for (var i = 0; i < many; i++) ja_rect(seas[i][0], max(0, sea_y), seas[i][1] - seas[i][0], VH, 0x00cdf9, 0.16);
	ja_things(c, left, cam, T_DECOR);
	ja_things(c, left, cam, T_OBSTACLE);
	ja_things(c, left, cam, T_GRAPE);
	for (var i = 0; i < array_length(g.bubbles); i++) {
		var b = g.bubbles[i];
		if (b.y > SEA) ja_ring(b.x - left, b.y - cam, b.big);
	}
	ja_things(c, left, cam, T_ENEMY);
	var px = off + j.x;
	var py = j.y - cam;
	ja_bubble(px, py, true);
	ja_julia(px, py);
	ja_bubble(px, py, false);
	if (sea_y > -20 && sea_y < VH + 20) {
		global.alpha = 0.6;
		for (var i = 0; i < many; i++) {
			if (seas[i][1] <= seas[i][0]) continue;
			ja_clip(seas[i][0], seas[i][1], 0);
			ja_water(left, sea_y, seas[i][0], seas[i][1]);
			ja_clip_off();
		}
		global.alpha = 1;
	}
	for (var i = 0; i < array_length(g.splashes); i++) ja_draw("splash", g.splashes[i].f, g.splashes[i].x - left - 24, sea_y - 45);
	for (var i = 0; i < array_length(g.pops); i++) ja_draw("grapeDestroy", g.pops[i].f, g.pops[i].x - left - 24, g.pops[i].y - cam - 24);
	for (var i = 0; i < array_length(g.bits); i++) {
		var b = g.bits[i];
		draw_sprite_ext(spr_pixel, 0, ja_round(b.x - left) + global.sx, ja_round(b.y - cam) + global.sy, b.size, b.size, 0, b.color, 1);
	}
	global.sx = 0;
	global.sy = 0;
	if (g.flash > 0) ja_rect(0, 0, VW, VH, 0xffffff, g.flash / 12);

	ja_draw_alerts(left, cam);
	if (g.fin > 0) { ja_draw_end(); return; }
	ja_hud();
	if (g.banner > 0 && !g.paused) {
		var t = 130 - g.banner;
		var drop = 0;
		if (t < 14) drop = (1 - ja_smooth(t / 14)) * -40;
		else if (g.banner < 14) drop = (1 - ja_smooth(g.banner / 14)) * -40;
		ja_text(global.world_names[$ c.legs[g.world].world], VW / 2, 14 + drop, "big", 0.5);
	}
	ja_hints();
	if (g.paused) { ja_draw_pause(); return; }
	if (g.resume > 0) ja_text(ceil(g.resume / 25), VW / 2, VH / 2 - 30, "big", 0.5);
	if (global.touch) ja_draw_touch();
}

function ja_draw_alerts(left, cam) {
	var g = G;
	if (g.dead > 0 || g.paused) return;
	var coming = ja_ahead(left + VW);
	for (var i = 0; i < array_length(coming); i++) {
		var px = VW - 28;
		var py = ja_clamp(ja_enemy_y(coming[i], g.scroll + JULIA_X) - cam - 10, 40, VH - 40);
		if (global.touch && py > VH - 145) px -= 60;
		ja_draw("alert", (global.frame / 9) mod 2, px, py);
	}
}

function ja_hud() {
	var g = G;
	var world = g.course.legs[max(0, g.world)].world;
	ja_draw("hud", global.themes[$ world], 6, 6);
	var bubble = g.j.bubble;
	if (bubble > 0) ja_draw("scoreboard_bar", ceil(bubble / BUBBLE_TIME * 12), 6, 6);
	else if (g.charge >= GRAPES_TO_POWER) {
		g.full_frame += 0.12;
		ja_draw("scoreboard_bar_full", g.full_frame mod 13, 6, 6);
	} else ja_draw("scoreboard_bar", g.charge / GRAPES_TO_POWER * 12, 6, 6);
	ja_text(ja_points(), 42, 17);
	ja_text(g.grapes, 42, 46);
	ja_button("pause", 0);
}

// As teclas, só a quem está ao teclado, nas primeiras partidas e quando fazem falta
function ja_hints() {
	var g = G;
	if (global.touch || g.paused || g.resume > 0) return;
	if (g.charge >= GRAPES_TO_POWER && g.j.bubble == 0 && SV.runs < 6) { ja_text("E  Bolha", 90, 34, "gold"); return; }
	if (SV.runs > 2) return;
	if (g.world == 0 && g.steps < 260) ja_text("Espaço  Saltar     Seta para baixo  Descer", VW / 2, VH - 16, "white", 0.5);
	if (g.world == 1 && g.banner > 0) ja_text("Espaço  Subir     Seta para baixo  Descer", VW / 2, VH - 16, "white", 0.5);
}

function ja_draw_touch() {
	if (G.dead > 0) return;
	ja_draw("touch_down", ja_held("down") ? 1 : 0, 8, VH - 62);
	ja_draw("touch_up", ja_held("up") ? 1 : 0, VW - 64, VH - 62);
	ja_special(VW - 64, VH - 124);
}

function ja_button(name, dy) {
	var at = ja_button_at(name);
	var down = (is_struct(global.pending) && global.pending.name == name) || ja_held(name);
	var art_name = "button_" + ja_button_art(name);
	ja_draw(art_name, down ? 1 : 0, at[0], at[1] + dy);
	var label = ja_button_label(name);
	if (label != "") ja_text(label, at[0] + global.art[$ art_name].w / 2, at[1] + 10 + dy + (down ? 1 : 0), "white", 0.5);
}

// ---------- Ecrãs ----------

function ja_mid(w) {
	return ja_round((VW - w) / 2);
}

function ja_panel_y() {
	return ja_round((VH - 136) / 2) + 6;
}

function ja_home_y() {
	return max(0, ja_round((VH - VIEW_H) * 0.5));
}

function ja_sand(k) {
	return ((k * 7) mod 10) < 4;
}

function ja_draw_home() {
	var extra = VH - VIEW_H;
	ja_rect(0, 0, VW, extra, 0x1f2f55);
	ja_strip("menu_sky", global.home_scroll * 0.06, extra);
	// Areia a passar por baixo dos pés da Julia
	var x0 = floor(global.home_scroll);
	var h = global.art.ground_desert_l.h;
	for (var i = floor(x0 / TILE); i * TILE < x0 + VW; i++) {
		var on = ja_sand(i);
		ja_draw("ground_desert_l", on ? (ja_sand(i - 1) ? 1 : 2) : 0, i * TILE - x0, VH - h);
		ja_draw("ground_desert_r", on ? (ja_sand(i + 1) ? 1 : 2) : 0, i * TILE + 16 - x0, VH - h);
	}
	ja_draw("player_run", (global.frame * 0.17) mod 8, 62 - 16, extra + GROUND - 17 - 16);
	// O logótipo é o desenho original, reduzido para um tamanho em que cada pixel dele ocupa um número inteiro
	// de pixels do ecrã (dois terços, três quartos ou quatro quintos, conforme o aparelho): nada se mistura
	// Sobe e desce em passos de um pixel do ecrã, não de um pixel do desenho, para o balanço ser suave
	var f = global.fine;
	var sc = f == 1 ? 0.75 : max(1, floor(0.8 * f)) / f;
	var logo = global.art.logo;
	if (f == 1) gpu_set_texfilter(true);
	draw_sprite_ext(logo.spr, 0, round((VW - logo.w * sc) / 2 * f) / f + logo.ox * sc, ja_home_y() + 22 + round(sin(global.frame / 40) * 2 * f) / f + logo.oy * sc, sc, sc, 0, c_white, 1);
	gpu_set_texfilter(false);
	ja_button("play", 0);
	ja_button("sound", 0);
	if (SV.record > 0) ja_text("Recorde " + string(SV.record), VW - 14, VH - 17, "gold", 1);
	// O número da versão, para se ver logo se o jogo instalado é o último
	ja_text("v0." + string(VERSION), 6, 6);
}

function ja_draw_pause() {
	ja_rect(0, 0, VW, VH, 0x0c1422, 0.55);
	ja_draw("panel", 0, ja_mid(210), ja_panel_y());
	ja_text("Pausa", VW / 2, ja_panel_y() + 18, "big", 0.5);
	ja_button("resume", 0);
	ja_button("restart", 0);
	ja_button("sound2", 0);
	ja_button("leave", 0);
}

function ja_draw_end() {
	var g = G;
	var k = min(1, g.fin / 30) - 1;
	var drop = ja_round((2.4 * k * k * k + 1.4 * k * k) * 260);
	ja_rect(0, 0, VW, VH, 0x0c1422, min(0.5, g.fin / 40));
	var px = ja_mid(210);
	var py = ja_panel_y() + drop;
	ja_draw("panel", 0, px, py);
	// Sentada em cima do quadro, como no logótipo
	ja_draw("player_jump", 5, px + 158, py - 24);
	var count = ja_round(g.points * ja_clamp((g.fin - 30) / 45, 0, 1));
	var best = g.points > g.old_record;
	var shown = best && g.fin > 78;
	ja_text(shown ? "Novo recorde!" : "Fim da corrida", VW / 2, py + 14, "big", 0.5);
	ja_text("Pontos", px + 40, py + 42, "soft");
	ja_text(count, px + 170, py + 42, "gold", 1);
	ja_text("Uvas", px + 40, py + 58, "soft");
	ja_text(g.grapes, px + 170, py + 58, "white", 1);
	ja_text("Recorde", px + 40, py + 74, "soft");
	ja_text((shown || !best) ? SV.record : g.old_record, px + 170, py + 74, "white", 1);
	ja_button("again", drop);
	ja_button("home", drop);
}

// O círculo que fecha e abre entre ecrãs
function ja_draw_fade() {
	var f = global.fade;
	var t = f.t < 18 ? 1 - f.t / 18 : (f.t - 18) / 18;
	var r = point_distance(0, 0, VW, VH) * 0.55 * t;
	for (var py = 0; py < VH; py += 2) {
		var d = py - VH / 2;
		var half = abs(d) < r ? ja_round(sqrt(r * r - d * d) / 2) * 2 : 0;
		ja_rect(0, py, max(0, ja_round(VW / 2 - half)), 2, 0x131313);
		ja_rect(ja_round(VW / 2 + half), py, VW, 2, 0x131313);
	}
}

// Desenha o ecrã atual na folha do jogo. A folha é a vista de sempre ampliada um número inteiro de vezes (até
// três, ou menos se o aparelho não aguentar), e tudo se desenha lá já ampliado: assim o que roda, como a Julia a nadar, roda com
// a finura do ecrã em vez de se partir em degraus. Nos testes a folha fica no tamanho da vista, para as fotografias; com "fino" no modo de teste fica como no jogo.
function ja_paint() {
	var k = (global.test == "" || string_pos("fino", global.test) > 0) ? min(global.times, global.cap) : 1;
	global.fine = k;
	if (!surface_exists(global.surf)) global.surf = surface_create(VW * k, VH * k);
	surface_set_target(global.surf);
	matrix_set(matrix_world, matrix_build(0, 0, 0, 0, 0, 0, k, k, 1));
	ja_clip_off();
	draw_clear(c_black);
	gpu_set_texfilter(false);
	global.alpha = 1;
	global.sx = 0;
	global.sy = 0;
	if (global.upright) {
		ja_rect(0, 0, VW, VH, 0x1f2f55);
		ja_text("Roda o telemóvel", VW / 2, VH / 2 - 7, "big", 0.5);
	} else {
		if (global.screen == "home") ja_draw_home();
		else ja_draw_game();
		ja_clip_off();
		if (is_struct(global.fade)) ja_draw_fade();
	}
	matrix_set(matrix_world, matrix_build_identity());
	surface_reset_target();
}

// Mede o tempo de cada imagem. Se o aparelho ficar abaixo das 60 por segundo durante três segundos seguidos,
// a folha passa a ser desenhada mais pequena, e fica assim até se fechar o jogo.
function ja_pace() {
	if (global.frame < 240 || delta_time > 100000) return;
	global.lag_t += delta_time;
	if (++global.lag_n < 90) return;
	global.slow = global.lag_t / global.lag_n > 21000 ? global.slow + 1 : 0;
	global.lag_t = 0;
	global.lag_n = 0;
	if (global.slow < 2 || global.fine <= 1) return;
	global.slow = 0;
	global.cap = global.fine - 1;
	if (surface_exists(global.surf)) surface_free(global.surf);
	global.surf = -1;
}

// Põe a folha no ecrã; o acerto final, menor do que um pixel, é suavizado
function ja_render() {
	// antes de pintar: se a folha mudar de tamanho, é refeita já nesta imagem
	if (global.test == "") ja_pace();
	if (global.test == "" && global.frame mod 2 == 0) ja_wave_fill();
	// Nos testes pinta-se uma vez por fotografia: pintar faz andar as animações
	if (global.test == "" || global.t_paint) ja_paint();
	if (global.test != "") global.t_paint = false;
	draw_clear(c_black);
	if (!surface_exists(global.surf)) return;
	var k = global.times;
	gpu_set_blendenable(false);
	var sheet = global.surf;
	if (global.fine != k) {
		// a folha é mais pequena do que o ecrã: primeiro amplia-se pixel a pixel, para os cantos ficarem vivos
		if (!surface_exists(global.big)) global.big = surface_create(VW * k, VH * k);
		surface_set_target(global.big);
		gpu_set_texfilter(false);
		draw_surface_stretched(global.surf, 0, 0, VW * k, VH * k);
		surface_reset_target();
		sheet = global.big;
	}
	gpu_set_texfilter(true);
	draw_surface_stretched(sheet, global.ox, global.oy, VW * global.zoom, VH * global.zoom);
	gpu_set_texfilter(false);
	gpu_set_blendenable(true);
}
