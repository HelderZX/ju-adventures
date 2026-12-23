// O percurso e as regras do jogo, passo a passo iguais aos de web/course.js, que é a versão que
// tools/check.js prova ter sempre passagem. tools/igual.js confirma que os dois dão o mesmo.
//
// O percurso faz-se em três passos, por esta ordem:
//   1. route   só o terreno: alturas, buracos, zonas calmas e difíceis
//   2. fill    obstáculos, inimigos e uvas, já a saber o terreno todo
//   3. piece   que desenho leva cada bloco, já com os dois vizinhos conhecidos
// A mesma semente dá sempre o mesmo percurso.

// ---------- Sorteio ----------

// As contas de 32 bits fazem-se em metades de 16, com números normais: assim dão o mesmo em Windows,
// Android e browser, e o mesmo que o Math.imul e os operadores de bits da versão web.
#macro U32 4294967296

function ja_u32(v) {
	return ((v mod U32) + U32) mod U32;
}

function ja_xor32(a, b) {
	var ah = floor(a / 65536);
	var bh = floor(b / 65536);
	return real(ah ^ bh) * 65536 + real((a - ah * 65536) ^ (b - bh * 65536));
}

function ja_or32(a, b) {
	var ah = floor(a / 65536);
	var bh = floor(b / 65536);
	return real(ah | bh) * 65536 + real((a - ah * 65536) | (b - bh * 65536));
}

// Multiplicação de 32 bits, como Math.imul
function ja_imul(a, b) {
	var ah = floor(a / 65536);
	var al = a - ah * 65536;
	var bh = floor(b / 65536);
	var bl = b - bh * 65536;
	return (((ah * bl + al * bh) mod 65536) * 65536 + al * bl) mod U32;
}

function ja_rnd(r) {
	r.s = (r.s + 1831565813) mod U32;
	var s = r.s;
	var t = ja_imul(ja_xor32(s, floor(s / 32768)), ja_or32(1, s));
	t = ja_xor32((t + ja_imul(ja_xor32(t, floor(t / 128)), ja_or32(61, t))) mod U32, t);
	return ja_xor32(t, floor(t / 16384)) / U32;
}

function ja_rnd_range(r, a, b) {
	return a + ja_rnd(r) * (b - a);
}

function ja_rnd_int(r, a, b) {
	return a + floor(ja_rnd(r) * (b - a + 1));
}

function ja_rnd_pick(r, list) {
	return list[floor(ja_rnd(r) * array_length(list))];
}

function ja_rnd_chance(r, p) {
	return ja_rnd(r) < p;
}

// Altura do salto ao fim de t passos
function ja_rise(t) {
	return JUMP * t - GRAVITY * t * (t - 1) / 2;
}

// ---------- O percurso ----------

function ja_course(seed) {
	var c = {
		seed: ja_u32(real(seed)),
		levels: [],  // nível de cada bloco; HOLE é um buraco
		stains: [],
		owner: [],   // a que mundo pertence cada bloco (número do mundo mais um)
		legs: [],    // um por mundo atravessado
		things: [],  // obstáculos, inimigos, uvas e enfeites, por ordem
		lv: 0,       // nível em que o terreno vai, enquanto se faz
		first: 0,    // onde começam, em things, as coisas do mundo que se está a fazer
		legobs: [],  // os obstáculos desse mundo
	};
	ja_add_leg(c);
	return c;
}

function ja_extend(c, px) {
	while (array_length(c.levels) * TILE < px + 8 * TILE) ja_add_leg(c);
}

function ja_leg_at(c, px) {
	var i = max(0, floor(px / TILE));
	if (i < array_length(c.owner) && c.owner[i] > 0) return c.legs[c.owner[i] - 1];
	var n = array_length(c.legs) - 1;
	while (n > 0 && i < c.legs[n].from) n--;
	if (i < array_length(c.levels)) c.owner[i] = n + 1;
	return c.legs[n];
}

// Sobe aos poucos nos primeiros blocos de cada mundo
function ja_speed(c, px) {
	var leg = ja_leg_at(c, px);
	var before = global.speeds[ja_clamp(leg.n - 1, 0, LAST_SPEED)];
	return ja_mix(before, leg.vel, ja_smooth((px / TILE - leg.from) / 12));
}

function ja_level(c, i) {
	if (i < 0) return c.levels[0];
	if (i >= array_length(c.levels)) return BEYOND;
	return c.levels[i];
}

// Linha dos pés no ponto px, ou NONE se não houver chão
function ja_surface(c, px) {
	var lv = ja_level(c, floor(px / TILE));
	if (lv < 0) return NONE;
	return GROUND - STEP * lv + (ja_leg_at(c, px).sea ? SEA : 0);
}

// A linha de chão mais alta entre dois pontos
function ja_highest(c, a, b) {
	var top = NONE;
	var last = floor(b / TILE);
	for (var i = floor(a / TILE); i <= last; i++) {
		var sy = ja_surface(c, i * TILE);
		if (sy != NONE && (top == NONE || sy < top)) top = sy;
	}
	return top;
}

function ja_add_leg(c) {
	var n = array_length(c.legs);
	var world = global.worlds[n mod 4];
	var vel = global.speeds[min(n, LAST_SPEED)];
	var sea = world == "ocean";
	var seconds = n == 0 ? 24 : (sea ? 24 : 28);
	var leg = {
		n: n, world: world, sea: sea, vel: vel, from: array_length(c.levels), size: ja_round(vel * 60 * seconds / TILE),
		hard: ja_clamp(0.12 + n * 0.1, 0, 1), to: 0, zones: [], lane: [],
	};
	array_push(c.legs, leg);
	c.first = array_length(c.things);
	c.legobs = [];
	var r = { s: ja_xor32(c.seed, ja_imul(n + 1, 2654435761)) };
	if (sea) {
		ja_route_sea(c, leg, r);
		ja_fill_sea(c, leg, r);
	} else {
		ja_route_land(c, leg, r);
		ja_fill_land(c, leg, r);
	}
	ja_decorate(c, leg, r);
	leg.to = array_length(c.levels);
	// Põe as coisas novas por ordem, sem trocar as que estão no mesmo sítio
	var list = c.things;
	var count = array_length(list);
	for (var i = c.first; i < count; i++) {
		var t = list[i];
		var k = i - 1;
		while (k >= 0 && list[k].x > t.x) {
			list[k + 1] = list[k];
			k--;
		}
		list[k + 1] = t;
	}
	c.first = count;
	c.legobs = [];
}

// ---------- Terra ----------

function ja_flat(c, k) {
	for (var i = 0; i < k; i++) array_push(c.levels, c.lv);
}

function ja_gap(c, k) {
	for (var i = 0; i < k; i++) array_push(c.levels, HOLE);
}

function ja_change(c, r) {
	var by;
	if (c.lv == 0) by = 1;
	else if (c.lv == 3) by = -1;
	else by = ja_rnd_pick(r, [-1, 1]);
	c.lv = ja_clamp(c.lv + by, 0, 3);
}

// Passos que se dão a quem joga entre cair de um salto e ter de dar o seguinte
function ja_react(leg) {
	return ja_round(ja_mix(32, 11, leg.hard));
}

function ja_route_land(c, leg, r) {
	var v = leg.vel;
	var react = ja_react(leg);
	var tread = ceil((AIR * 0.8 + react) * v / TILE); // patamar entre dois saltos
	var after = ceil((AIR + react) * v / TILE);
	var widest = floor(((AIR - 9) * v + 18) / TILE);  // buraco mais largo com 9 passos de folga
	var out = c.levels;
	leg.zones = [];
	c.lv = 0;
	// O ritmo: aperta aos poucos, chega ao ponto alto e descansa
	var beat = [0.25, 0.5, 0.75, 1, 0, 0.45, 0.8, 0];
	var last_block = leg.from + leg.size;
	var from = array_length(out);
	ja_flat(c, leg.n == 0 ? 11 : 9);
	array_push(leg.zones, { from: from, to: array_length(out), calm: true, tension: 0 });
	var last = "";
	for (var k = 0; array_length(out) < last_block; k++) {
		var b = beat[k mod 8];
		var tension = b * leg.hard;
		from = array_length(out);
		if (b == 0) {
			ja_flat(c, ja_rnd_int(r, 5, 7));
			array_push(leg.zones, { from: from, to: array_length(out), calm: true, tension: 0 });
			continue;
		}
		var names = ["plain", "stairs", "hill"];
		if (c.lv > 0) array_push(names, "valley", "stairs");
		if (leg.n > 0 || k > 2) array_push(names, "hole", "hole");
		if (tension > 0.4) array_push(names, "islands", "plain");
		var left = [];
		for (var i = 0; i < array_length(names); i++) if (names[i] != last) array_push(left, names[i]);
		var name = ja_rnd_pick(r, left);
		last = name;
		switch (name) {
			case "plain":
				ja_flat(c, ja_rnd_int(r, after + 2, after * 2 + 2));
				break;
			case "stairs":
				var up = c.lv < 2;
				for (var i = ja_rnd_int(r, 1, up ? 3 - c.lv : c.lv); i > 0; i--) {
					c.lv += up ? 1 : -1;
					if (up) ja_flat(c, tread + ja_rnd_int(r, 0, 1));
					else ja_flat(c, ja_rnd_int(r, 2, 4));
				}
				ja_flat(c, ja_rnd_int(r, 1, 3));
				break;
			case "hill":
				if (c.lv > 2) { c.lv--; ja_flat(c, 3); }
				c.lv++;
				ja_flat(c, tread + ja_rnd_int(r, 1, after));
				c.lv--;
				ja_flat(c, ja_rnd_int(r, 3, 5));
				break;
			case "valley":
				if (c.lv == 0) { c.lv++; ja_flat(c, tread + 1); }
				c.lv--;
				ja_flat(c, tread + ja_rnd_int(r, 1, after));
				c.lv++;
				ja_flat(c, tread + 1);
				break;
			case "hole":
				ja_flat(c, ceil(react * v / TILE) + 1);
				ja_gap(c, ja_rnd_int(r, 1, widest));
				if (ja_rnd_chance(r, 0.4)) ja_change(c, r);
				ja_flat(c, after + ja_rnd_int(r, 0, 2));
				break;
			case "islands":
				ja_flat(c, ceil(react * v / TILE) + 1);
				for (var i = ja_rnd_int(r, 1, 2); i > 0; i--) {
					ja_gap(c, ja_rnd_int(r, 1, max(1, widest - 1)));
					if (ja_rnd_chance(r, 0.5)) ja_change(c, r);
					ja_flat(c, tread + ja_rnd_int(r, 0, 1));
				}
				ja_gap(c, 1);
				ja_flat(c, after);
				break;
		}
		array_push(leg.zones, { from: from, to: array_length(out), calm: false, tension: tension });
	}
	// Volta ao nível do mar para a praia
	from = array_length(out);
	while (c.lv > 0) { c.lv--; ja_flat(c, 2); }
	ja_flat(c, 6);
	array_push(leg.zones, { from: from, to: array_length(out), calm: true, tension: 0 });
}

function ja_zone_at(leg, px) {
	var zones = leg.zones;
	var count = array_length(zones);
	for (var i = 0; i < count; i++) if (px < zones[i].to * TILE) return zones[i];
	return zones[count - 1];
}

function ja_fill_land(c, leg, r) {
	var v = leg.vel;
	var react = ja_react(leg);
	var florest = leg.world == "florest";
	var runs = [];
	var total = array_length(c.levels);
	for (var i = leg.from; i < total; i++) {
		var lv = c.levels[i];
		var count = array_length(runs);
		if (count > 0 && runs[count - 1].level == lv) runs[count - 1].to = i + 1;
		else array_push(runs, { level: lv, from: i, to: i + 1 });
	}
	var free = leg.from * TILE + 6 * TILE; // a partir daqui a Julia está de certeza no chão e já viu o que vem
	if (leg.n == 0) free += 5 * TILE;
	var many = array_length(runs);
	for (var k = 0; k < many; k++) {
		var run = runs[k];
		var a = run.from * TILE;
		var b = run.to * TILE;
		if (run.level == HOLE) {
			// O salto mais tardio sai da borda e cai um salto inteiro depois
			free = max(free, a + 9 + (AIR + 5) * v + react * v * 0.6);
			ja_arc(c, (a + b) / 2, runs[k - 1].level, v, leg, r, 0.5);
			continue;
		}
		if (k > 0) {
			var before = runs[k - 1];
			if (before.level != HOLE && before.level < run.level) {
				free = max(free, a - 14 + AIR * v + react * v * 0.6);
				ja_arc(c, a + 2, before.level, v, leg, r, 0.25);
			} else if (before.level != HOLE) free = max(free, a + 9 + 12 * v);
		}
		var jump_next = k + 1 < many && (runs[k + 1].level == HOLE || runs[k + 1].level > run.level);
		var limit = jump_next ? b - (27 + react) * v : b - 20;
		var gy = GROUND - STEP * run.level;
		for (var guard = 0; guard < 40; guard++) {
			var px = max(free + 12 + 6 * v, a + 20);
			var zone = ja_zone_at(leg, px);
			if (zone.calm) {
				var stop = min(b, zone.to * TILE);
				if (stop - free > 5 * TILE) {
					if (ja_rnd_chance(r, ja_mix(0.7, 0.4, leg.hard))) ja_line(c, max(a + 24, free + 16), stop - 24, gy, r);
				}
				free = max(free, zone.to * TILE);
				if (zone.to * TILE >= b) break;
				continue;
			}
			if (leg.n == 0) px += ja_rnd_range(r, 1, 4) * TILE;
			var spread = ja_rnd_range(r, 0, ja_mix(8, 0.5, zone.tension)) * TILE;
			px += spread * ja_rnd(r);
			px = ceil(px / 8) * 8;
			if (px > limit) break;
			var roll = ja_rnd(r);
			var placed = false;
			if (roll < 0.16 && leg.n > 0) {
				if (ja_enemy(c, "pidgeon", px, gy - 10, "dive")) {
					ja_arc(c, px, run.level, v, leg, r, 0.3);
					free = px + 27 * v + react * v;
					placed = true;
				}
			}
			if (!placed && roll < 0.28 && zone.tension > 0.1 && px + 14 * v < b) {
				if (ja_enemy(c, "pidgeon", px + 6 * v, gy - 60, "level")) {
					if (ja_rnd_chance(r, 0.6)) ja_line(c, px - 30, px + 40, gy, r);
					free = px + 20 * v;
					placed = true;
				}
			}
			if (!placed) {
				var wide = false;
				if (v >= 2.5 && zone.tension > 0.45 && px + 16 <= limit && px + 36 < b) wide = ja_rnd_chance(r, 0.35);
				var kind;
				if (leg.n == 0) kind = ja_rnd_pick(r, [0, 0, 2]);
				else if (wide) kind = ja_rnd_pick(r, [0, 2]);
				else kind = ja_rnd_int(r, 0, 3);
				if (wide && florest) kind = ja_rnd_pick(r, [0, 1, 3]);
				ja_obstacle(c, leg.world, px, gy, kind);
				if (wide) ja_obstacle(c, leg.world, px + 16, gy, 0);
				ja_arc(c, px + (wide ? 8 : 0), run.level, v, leg, r, 0.4);
				free = px + (wide ? 16 : 0) + (27 + react) * v;
			}
		}
	}
}

function ja_obstacle(c, world, px, py, kind) {
	var t = { type: T_OBSTACLE, world: world, kind: kind, x: px, y: py, box: global.obstacles[$ world][kind], gone: false,
		art_name: "obstacle_" + world + string(kind + 1) };
	array_push(c.things, t);
	array_push(c.legobs, t);
}

function ja_grape(c, px, py) {
	array_push(c.things, { type: T_GRAPE, x: px, y: py, gone: false });
}

// Uvas ao longo do salto certo por cima de px
function ja_arc(c, px, level, v, leg, r, chance) {
	if (!ja_rnd_chance(r, chance * ja_mix(1.25, 0.6, leg.hard))) return;
	var ts = ja_rnd_chance(r, 0.5) ? [8, 16, 24] : [5, 12, 20, 27];
	var limit = array_length(c.levels) * TILE - 8;
	var count = array_length(ts);
	for (var i = 0; i < count; i++) {
		var gx = px + (ts[i] - 16) * v;
		if (!(gx < limit)) return;
		if (!ja_room_for(c, gx, GROUND - STEP * level - 17 - ja_rise(ts[i]))) return;
	}
	for (var i = 0; i < count; i++) ja_grape(c, px + (ts[i] - 16) * v, GROUND - STEP * level - 17 - ja_rise(ts[i]));
}

// Uvas em fila, a acompanhar o chão
function ja_line(c, a, b, py, r) {
	var k = min(ja_rnd_int(r, 3, 5), floor((b - a) / 22));
	var from = a + max(0, (b - a - k * 22) * ja_rnd(r));
	for (var i = 0; i < k; i++) {
		if (ja_room_for(c, from + i * 22, py - 18)) ja_grape(c, from + i * 22, py - 18);
	}
}

function ja_blocks(t, gx, gy) {
	if (t.type == T_GRAPE) return abs(t.x - gx) < 17 && abs(t.y - gy) < 17;
	if (t.type != T_OBSTACLE) return false;
	var box = t.box;
	return gx + 9 > t.x + box[0] - 3 && gx - 9 < t.x + box[2] + 3 && gy + 9 > t.y + box[1] - 3;
}

// Uma uva não fica dentro do chão nem em cima de um obstáculo ou de outra uva
function ja_room_for(c, gx, gy) {
	var sy = ja_surface(c, gx - 8);
	if (sy != NONE && gy + 9 > sy - 4) return false;
	sy = ja_surface(c, gx + 8);
	if (sy != NONE && gy + 9 > sy - 4) return false;
	var list = c.things;
	// As dos mundos anteriores estão por ordem: só as que ficam perto interessam
	for (var i = ja_first_at(list, gx - 40, c.first); i < c.first; i++) {
		if (list[i].x > gx + 40) break;
		if (ja_blocks(list[i], gx, gy)) return false;
	}
	var count = array_length(list);
	for (var i = c.first; i < count; i++) if (ja_blocks(list[i], gx, gy)) return false;
	return true;
}

// Os obstáculos a menos de reach de px
function ja_near_obstacles(c, px, reach) {
	var out = [];
	var list = c.things;
	for (var i = ja_first_at(list, px - reach, c.first); i < c.first; i++) {
		var t = list[i];
		if (t.x >= px + reach) break;
		if (t.type == T_OBSTACLE && abs(t.x - px) < reach) array_push(out, t);
	}
	var obs = c.legobs;
	var count = array_length(obs);
	for (var i = 0; i < count; i++) if (abs(obs[i].x - px) < reach) array_push(out, obs[i]);
	return out;
}

// Só fica se, em todo o caminho que se vê, não atravessar chão nem obstáculos
function ja_enemy(c, name, ex, ey, path) {
	var info = global.enemies[$ name];
	var e = { type: T_ENEMY, name: name, x: ex, y: ey, path: path, ratio: info.ratio, box: info.box, art: info.art, gone: false, alerted: false };
	var art = info.art;
	var low = info.box[3];
	var sea = ey > SEA;
	var dxs = [art[0] + 4, 0, art[2] - 4];
	for (var ahead = 560; ahead > -130; ahead -= 6) {
		var px = ex - ahead;
		var ax = ex + e.ratio * ahead;
		if (ax > px + 520 || ax < px - 90) continue;
		var ay = ja_enemy_y(e, px);
		if (sea && ay + art[1] < SEA + 2) return false;
		for (var d = 0; d < 3; d++) {
			var sy = ja_surface(c, ax + dxs[d]);
			var under = sea ? sy : (sy == NONE ? NONE : sy - 2);
			if (under != NONE && ay + low + 1 > under) {
				if (sea || !ja_leg_at(c, ax + dxs[d]).sea) return false;
			}
		}
		var near = ja_near_obstacles(c, ax, 60);
		for (var i = 0; i < array_length(near); i++) {
			var t = near[i];
			if (ax + art[2] - 3 > t.x + t.box[0] && ax + art[0] + 3 < t.x + t.box[2] && ay + low + 2 > t.y + t.box[1]) return false;
		}
	}
	array_push(c.things, e);
	return true;
}

// ---------- Mar ----------

function ja_route_sea(c, leg, r) {
	var out = c.levels;
	var last_block = leg.from + leg.size;
	c.lv = 0;
	ja_flat(c, 11);
	while (array_length(out) < last_block - 14) {
		var by = ja_rnd_pick(r, c.lv == 0 ? [1] : (c.lv == 3 ? [-1] : [-1, 1, 1]));
		c.lv = ja_clamp(c.lv + by, 0, 3);
		ja_flat(c, ja_rnd_int(r, 2, 6));
	}
	while (c.lv > 0) { c.lv--; ja_flat(c, 2); }
	ja_flat(c, 12);

	// O canal: por onde se passa sempre. Sobe e desce devagar, sem nunca pedir mais do que a Julia nada
	var v = leg.vel;
	leg.lane = [];
	leg.zones = [];
	var beat = [0.3, 0.6, 1, 0, 0.5, 0.9, 0];
	var px = leg.from * TILE;
	var py = SEA + 78;
	array_push(leg.lane, [px, py]);
	px += 10 * TILE;
	array_push(leg.lane, [px, py]);
	var calm_from = (array_length(out) - 6) * TILE - 80 * v;
	for (var k = 0; true; k++) {
		var b = beat[k mod 7];
		var frames = ja_rnd_range(r, ja_mix(85, 60, leg.hard), 100);
		var to = px + frames * v;
		if (to > calm_from) break;
		var gap = ja_mix(38, 21, b * leg.hard);
		var low = ja_highest(c, px - TILE, to + TILE) - 14 - gap;
		var reach = 1.15 * frames;
		var high = SEA + 14 + gap;
		// De preferência muda de lado, para obrigar a nadar
		var mid = (low + high) / 2;
		var want;
		if (py < mid) want = ja_rnd_range(r, mid, low);
		else want = ja_rnd_range(r, high, mid);
		var goal = b == 0 ? ja_clamp(mid, py - 40, py + 40) : ja_clamp(want, py - reach, py + reach);
		array_push(leg.zones, { x: px, to: to, tension: b * leg.hard, calm: b == 0, gap: gap });
		px = to;
		py = ja_clamp(goal, high, low);
		array_push(leg.lane, [px, py]);
	}
	array_push(leg.lane, [array_length(out) * TILE, py]);
}

function ja_lane_at(leg, px) {
	var l = leg.lane;
	var count = array_length(l);
	for (var i = 1; i < count; i++) {
		if (px <= l[i][0]) return ja_mix(l[i - 1][1], l[i][1], ja_smooth((px - l[i - 1][0]) / (l[i][0] - l[i - 1][0])));
	}
	return l[count - 1][1];
}

function ja_fish_path(name) {
	switch (name) {
		case "fish1": return "level";
		case "fish2": return "sway";
		case "fish3": return "wave";
	}
	return "bob";
}

function ja_fill_sea(c, leg, r) {
	var v = leg.vel;
	var last = "";
	var next = leg.lane[1][0] + 40;
	var zones = leg.zones;
	var every = ["fish1", "fish2", "fish3", "fish4"];
	for (var n = 0; n < array_length(zones); n++) {
		var z = zones[n];
		if (z.calm) {
			if (ja_rnd_chance(r, ja_mix(1, 0.6, leg.hard))) ja_swim_line(c, leg, z.x + 20, z.to, r);
			next = max(next, z.to);
			continue;
		}
		var grapes = ja_rnd_chance(r, ja_mix(0.5, 0.25, leg.hard));
		while (next < z.to) {
			var px = next;
			next += ja_mix(96, 38, z.tension) * v * ja_rnd_range(r, 0.85, 1.2);
			var py = ja_lane_at(leg, px);
			var left = [];
			for (var i = 0; i < 4; i++) if (every[i] != last) array_push(left, every[i]);
			var name = ja_rnd_pick(r, left);
			last = name;
			var both = false;
			if (z.tension > 0.5) both = ja_rnd_chance(r, z.tension * 0.6);
			// Do lado para onde há mais água, senão do outro
			var down = ja_surface(c, px) - py > py - SEA ? 1 : -1;
			var sides;
			if (both) sides = [down, -down];
			else sides = [ja_rnd_chance(r, 0.75) ? down : -down];
			for (var i = 0; i < array_length(sides); i++) {
				var side = sides[i];
				var fish = name;
				if (side != down) fish = ja_rnd_pick(r, ["fish2", "fish4", "fish3"]);
				var info = global.enemies[$ fish];
				var path = ja_fish_path(fish);
				var gap = z.gap + 6 + (path == "wave" ? 7 : 3) + ja_rnd_range(r, 0, ja_mix(26, 6, z.tension));
				var at = side > 0 ? py + gap - info.box[1] : py - gap - info.box[3];
				if (at + info.art[1] > SEA + 4) ja_enemy(c, fish, px, at, path);
			}
			if (grapes && z.to - px > 70) ja_swim_line(c, leg, px + 24, z.to, r);
			grapes = false;
		}
	}
	// Corais no fundo, onde não tapam o canal nem o caminho dos peixes
	var fishes = [];
	var list = c.things;
	for (var i = 0; i < array_length(list); i++) if (list[i].type == T_ENEMY && list[i].x > leg.from * TILE) array_push(fishes, list[i]);
	var many = array_length(fishes);
	var cx = (leg.from + 9) * TILE;
	var stop = array_length(c.levels) * TILE - 90 * v;
	while (cx < stop) {
		cx += ja_rnd_range(r, 34, 110);
		cx = ja_round(cx / 8) * 8;
		var cy = ja_surface(c, cx);
		if (ja_surface(c, cx - 14) != cy || ja_surface(c, cx + 14) != cy || floor(cx / TILE) >= array_length(c.levels)) continue;
		var kind = ja_rnd_int(r, 0, 3);
		var top = cy + 3 + global.obstacles.ocean[kind][1];
		var gap = 38;
		for (var i = 0; i < array_length(zones); i++) if (cx < zones[i].to) { gap = zones[i].gap; break; }
		if (top < ja_lane_at(leg, cx - 30) + gap + 6 || top < ja_lane_at(leg, cx) + gap + 6 || top < ja_lane_at(leg, cx + 30) + gap + 6) continue;
		var hit = false;
		for (var i = 0; i < many && !hit; i++) {
			var e = fishes[i];
			if (abs(e.x - cx) > 420) continue;
			var art = e.art;
			for (var ahead = 540; ahead > -130; ahead -= 6) {
				var ax = e.x + e.ratio * ahead;
				if (ax > e.x - ahead + 520) continue;
				if (ax + art[2] > cx - 14 && ax + art[0] < cx + 14) {
					if (ja_enemy_y(e, e.x - ahead) + art[3] > top - 6) { hit = true; break; }
				}
			}
		}
		if (!hit) ja_obstacle(c, "ocean", cx, cy, kind);
	}
}

function ja_swim_line(c, leg, a, b, r) {
	var k = min(ja_rnd_int(r, 3, 5), floor((b - a) / 24));
	for (var i = 0; i < k; i++) {
		var gy = ja_lane_at(leg, a + i * 24);
		if (ja_room_for(c, a + i * 24, gy)) ja_grape(c, a + i * 24, gy);
	}
}

// ---------- Desenho do chão ----------

// Manchas e enfeites sem perigo
function ja_decorate(c, leg, r) {
	var total = array_length(c.levels);
	for (var i = leg.from; i < total;) {
		var on = ja_rnd_chance(r, 0.4);
		var k = ja_rnd_int(r, 1, on ? 4 : 5);
		for (var n = 0; n < k && i < total; n++) {
			c.stains[i] = on && c.levels[i] != HOLE;
			i++;
		}
	}
	var count = leg.world == "desert" ? 2 : 4;
	for (var i = leg.from + 1; i < total - 1; i++) {
		var lv = c.levels[i];
		if (lv == HOLE || c.stains[i] || c.levels[i - 1] != lv || c.levels[i + 1] != lv) continue;
		if (!ja_rnd_chance(r, 0.3)) continue;
		var px = i * TILE + ja_rnd_int(r, 8, 24);
		if (array_length(ja_near_obstacles(c, px, 24)) > 0) continue;
		var kind = ja_rnd_int(r, 0, count - 1);
		var py = ja_surface(c, px) - ja_rnd_int(r, 0, 4);
		array_push(c.things, { type: T_DECOR, world: leg.world, kind: kind, x: px, y: py, gone: false, art_name: "decor_" + leg.world + string(kind) });
	}
}

function ja_stained(c, i) {
	return i >= 0 && i < array_length(c.stains) && c.stains[i];
}

// Metade de uma peça: 0 plano, 1 plano com mancha que continua, 2 plano com mancha que acaba,
// 3 degrau, 4 degrau com mancha, 5 parede, 6 parede com mancha
function ja_half(c, leg, i, k) {
	var stain = ja_stained(c, i);
	var same = k < 0 || ja_leg_at(c, k * TILE) == leg;
	if (!same && leg.sea) return stain ? 2 : 0; // encostado à parede de terra
	var beside = same ? ja_level(c, k) : HOLE;
	if (beside < 0) return stain ? 6 : 5;
	var lv = ja_level(c, i);
	if (beside < lv) return stain ? 4 : 3;
	if (!stain) return 0;
	return (beside == lv && ja_stained(c, k)) ? 1 : 2;
}

// A peça de cada bloco. Cada metade olha para o seu vizinho, e os dois já existem.
function ja_piece(c, i) {
	var lv = ja_level(c, i);
	if (lv < 0) return undefined;
	var leg = ja_leg_at(c, i * TILE);
	return { world: leg.world, level: lv, l: ja_half(c, leg, i, i - 1), r: ja_half(c, leg, i, i + 1) };
}

// ---------- Inimigos ----------

// Onde está um inimigo quando a Julia vai em px. Só depende disso: joga-se sempre o mesmo percurso.
function ja_enemy_x(e, px) {
	return e.x + e.ratio * (e.x - px);
}

function ja_enemy_y(e, px) {
	var ahead = e.x - px;
	switch (e.path) {
		case "dive":
			var off = e.ratio * ahead;
			if (off > 30) return e.y - min(80, (off - 30) * 0.42);
			if (off < -16) return e.y - (-16 - off) * 0.5;
			return e.y;
		case "wave": return e.y + 15 * sin(ahead / 70);
		case "sway": return e.y + 6 * sin(ahead / 45);
		case "bob": return e.y + 4 * sin(ahead / 60);
	}
	return e.y;
}

// ---------- A Julia ----------

function ja_new_julia() {
	return { x: JULIA_X, y: GROUND - 17, vy: 0, state: "run", ground: true, coyote: 0, early: 0, bubble: 0,
		lift_x: 0, lift_y: 0, lift_to: 0, dead: "", wet: false };
}

// Um passo. scroll já avançou v neste passo. up e down: carregados; jump e drop: acabados de carregar.
// Devolve o que aconteceu: "jump", "land", "splash", "leap", "bounce" ou "".
// room: quanto ecrã há à esquerda do sítio onde a Julia corre; ela só se perde ao sair por esse lado
function ja_step_julia(c, j, scroll, v, up, down, jump, drop, room = 0) {
	var what = "";
	var px = scroll + j.x;
	var leg = ja_leg_at(c, px);
	if (jump) j.early = BUFFER;
	else if (j.early > 0) j.early--;
	if (j.bubble > 0) j.bubble--;

	if (j.state == "swim" || j.state == "lift") {
		j.x = ja_mix(j.x, JULIA_X, 0.05);
		var edge = leg.n + 1 < array_length(c.legs) ? c.legs[leg.n + 1].from * TILE : infinity;
		var jump_at = edge - 14 - 11 * v;
		if (j.state == "swim" && px > edge - 80 * v) {
			j.state = "lift";
			j.lift_x = px;
			j.lift_y = j.y;
			j.lift_to = jump_at;
		}
		if (j.state == "lift") {
			var before = j.y;
			j.y = ja_mix(j.lift_y, SEA - 3, ja_smooth((px - j.lift_x) / (j.lift_to - j.lift_x)));
			j.vy = j.y - before;
			if (px >= jump_at) {
				j.state = "jump";
				j.vy = -5.25;
				j.y += j.vy;
				j.ground = false;
				j.coyote = 0;
				j.early = 0;
				what = "leap";
			}
			return what;
		}
		var want = ((down ? 1 : 0) - (up ? 1 : 0)) * SWIM + GRAVITY / 2;
		j.vy += (want - j.vy) * 0.35;
		j.y += j.vy;
		if (j.y < SEA + 12) {
			j.y = SEA + 12;
			j.vy = max(0, j.vy);
		}
		var bed = ja_highest(c, max(px - 9, leg.from * TILE), px + 28);
		// Um degrau no fundo do mar empurra para cima em vez de travar
		if (bed != NONE && j.y > bed - 10) {
			j.y = max(bed - 10, j.y - 4 - max(0, j.vy));
			j.vy = min(0, j.vy);
		}
		return what;
	}

	// Terra
	var feet = j.y + 17;
	if (j.ground) {
		var sy = ja_highest(c, px - 9, px + 9);
		if (sy == NONE || sy > feet + 0.5) {
			j.ground = false;
			j.coyote = COYOTE;
			j.state = "jump";
		}
	} else if (j.coyote > 0) j.coyote--;
	if (!j.ground) j.vy += GRAVITY;
	if (drop && !j.ground && !leg.sea) j.vy = max(j.vy, JUMP);
	if (j.early > 0 && (j.ground || j.coyote > 0)) {
		j.vy = -JUMP;
		j.ground = false;
		j.coyote = 0;
		j.early = 0;
		j.state = "jump";
		what = "jump";
	}
	// Encostada a um degrau fica para trás, mas ainda pode saltar
	var wall = ja_surface(c, px + 14);
	if (!leg.sea && wall != NONE && !ja_leg_at(c, px + 14).sea && wall < j.y + 17 - 5) j.x -= v;
	// Livre do degrau volta ao lugar devagar: sem o limite dava uma corrida muito mais rápida do que o passo normal
	else j.x = min(ja_mix(j.x, JULIA_X, 0.05), j.x + 1.2);

	if (!j.ground) {
		j.y += j.vy;
		if (leg.sea && j.y >= SEA) {
			j.state = "swim";
			j.vy = min(j.vy, 5);
			return "splash";
		}
		if (j.vy >= 0 && !leg.sea) {
			// Pousa no chão que tinha por baixo; perdoa até 5 pixels numa esquina
			for (var d = -9; d <= 9; d += 18) {
				var sy = ja_surface(c, px + d);
				if (sy == NONE || ja_leg_at(c, px + d).sea) continue;
				if (feet <= sy + 5 && j.y + 17 >= sy) {
					j.y = sy - 17;
					j.vy = 0;
					j.ground = true;
					j.state = "run";
					what = "land";
					break;
				}
			}
		}
		if (!j.ground && !leg.sea && j.y > SEA - 14) {
			if (j.bubble > 0) {
				j.vy = -6.6;
				j.y = SEA - 14;
				what = "bounce";
			} else if (j.y > SEA + 30) j.dead = "hole";
		}
	}
	if (j.x < -20 - room) j.dead = "step";
	return what;
}

// O que a Julia está a tocar
function ja_touching(c, j, scroll, margin) {
	var px = scroll + j.x;
	var body = (j.state == "swim" || j.state == "lift") ? global.body_swim : global.body_land;
	var l = px + body[0] - margin;
	var r = px + body[2] + margin;
	var t = j.y + body[1] - margin;
	var b = j.y + body[3] + margin;
	var out = [];
	var list = c.things;
	var count = array_length(list);
	for (var i = ja_first_at(list, px - 60, count); i < count; i++) {
		var o = list[i];
		if (o.x >= px + 60) break;
		if (o.gone || o.type == T_DECOR) continue;
		var box = global.grape_box;
		var ax = o.x;
		var ay = o.y;
		if (o.type == T_OBSTACLE) {
			box = o.box;
			ay = o.y + 3;
		} else if (o.type == T_ENEMY) {
			box = o.box;
			ax = ja_enemy_x(o, scroll + JULIA_X);
			ay = ja_enemy_y(o, scroll + JULIA_X);
		}
		if (r > ax + box[0] && l < ax + box[2] && b > ay + box[1] && t < ay + box[3]) array_push(out, o);
	}
	return out;
}

// Primeira coisa a partir de px, nas primeiras count de uma lista ordenada
function ja_first_at(list, px, count) {
	var a = 0;
	var b = count;
	while (a < b) {
		var m = (a + b) div 2;
		if (list[m].x < px) a = m + 1;
		else b = m;
	}
	return a;
}
