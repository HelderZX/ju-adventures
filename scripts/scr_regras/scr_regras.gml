// O passo do jogo: a partida, a câmara, a morte, a pausa e os pontinhos. Igual a web/game.js.

function ja_land_top() {
	return -(VH - VIEW_H - BELOW);
}

// Chega a Julia mais para dentro, para o polegar esquerdo não a tapar
function ja_offset() {
	return min(74, max(global.touch ? 34 : 0, VW - MIN_W));
}

function ja_new_game() {
	var seed = global.asked_seed >= 0 ? global.asked_seed : floor(ja_random() * 1000000000);
	global.screen = "game";
	global.game = {
		course: ja_course(seed), seed: seed, j: ja_new_julia(), scroll: 0, v: 0, steps: 0,
		grapes: 0, charge: 0, safe: 0, leaving: false, cam: ja_land_top(), cam_v: 0, off: ja_offset(),
		bits: [], pops: [], splashes: [], bubbles: [],
		run: 0, jump_frame: 0, swim: 0, angle: 0, bubble_frame: 0, full_frame: 0, ready: -1,
		dead: 0, fin: 0, shake: 0, freeze: 0, flash: 0, paused: false, resume: 0,
		world: -1, banner: 0, old_record: SV.record, jump: false, drop: false, why: "", points: 0,
	};
}

function ja_go_home() {
	global.screen = "home";
	global.game = undefined;
}

function ja_points() {
	return floor(G.scroll / 16) + G.grapes * 5;
}

function ja_is_over() {
	return global.screen == "game" && G.dead > 0 && G.fin >= 30;
}

function ja_go_to(next) {
	if (!is_struct(global.fade)) global.fade = { t: 0, next: next };
}

function ja_held(name) {
	if (name == "up" && global.key_up) return true;
	if (name == "down" && global.key_down) return true;
	for (var i = 0; i < 5; i++) if (global.fingers[i] == name) return true;
	return false;
}

function ja_step() {
	global.frame++;
	if (is_struct(global.pending)) {
		global.pending.left--;
		if (global.pending.left <= 0) {
			var name = global.pending.name;
			global.pending = undefined;
			if (ja_button_on(name) && !is_struct(global.fade)) ja_button_run(name);
		}
	}
	if (is_struct(global.fade)) {
		global.fade.t++;
		if (global.fade.t == 18) {
			if (global.fade.next == "game") ja_new_game();
			else ja_go_home();
		}
		if (global.fade.t >= 36) global.fade = undefined;
	}
	if (global.screen == "home") global.home_scroll += 1.6;
	else ja_step_game();
}

function ja_step_game() {
	var g = G;
	if (global.upright) return;
	if (g.paused) return;
	if (g.resume > 0) {
		if (g.resume mod 25 == 0) ja_sound("count");
		g.resume--;
		return;
	}
	if (g.freeze > 0) { g.freeze--; return; }
	if (g.flash > 0) g.flash--;
	if (g.shake > 0) g.shake -= 0.25;
	if (g.banner > 0) g.banner--;
	ja_step_bits();
	if (g.dead > 0) { ja_step_dead(); return; }
	if (is_struct(global.fade) && global.fade.t >= 18 && g.steps == 0 && global.fade.t < 26) return;

	var c = g.course;
	var j = g.j;
	g.steps++;
	ja_extend(c, g.scroll + 1100);
	g.v = ja_speed(c, g.scroll + JULIA_X);
	g.scroll += g.v;
	g.off += (ja_offset() - g.off) * 0.1;

	var jump = g.jump;
	var drop = g.drop;
	g.jump = false;
	g.drop = false;
	var bubbled = j.bubble > 0;
	var before = j.state;
	var what = ja_step_julia(c, j, g.scroll, g.v, ja_held("up"), ja_held("down"), jump, drop, g.off);
	if (bubbled && j.bubble == 0) {
		g.safe = 45;
		ja_sound("pop");
		ja_burst(g.scroll + j.x, j.y, 18, [0xffffff, 0xc7cfdd, 0x94fdff], 2, 0.02, 0);
	}
	if (g.safe > 0) g.safe--;

	var px = g.scroll + j.x;
	if (what == "jump") { ja_sound("jump"); g.jump_frame = 0; ja_dust(px, j.y + 17); }
	if (what == "land") { ja_sound("land"); ja_dust(px, j.y + 17); }
	if (what == "bounce") { ja_sound("bounce"); g.jump_frame = 0; }
	if (what == "splash" || what == "leap") {
		ja_sound("splash");
		g.jump_frame = 0;
		array_push(g.splashes, { x: px, f: 0 });
		ja_burst(px, SEA - 6, 16, [0xffffff, 0x94fdff, 0x4ef6ff], 2.6, 0.12, -1.6);
	}

	// Animações, à cadência do original
	g.run += 0.2 * g.v / 2;
	g.jump_frame = min(9, g.jump_frame + 0.26);
	g.swim += 10 / 60;
	g.bubble_frame += 10 / 60;
	var lean = 0;
	if (j.state == "swim") lean = ja_clamp(j.vy * 7, -20, 20);
	else if (j.state == "lift") lean = ja_clamp(j.vy * 16, -42, 0);
	g.angle += (lean - g.angle) * (j.state == "swim" ? 0.12 : 0.2);
	if ((j.state == "swim" || j.state == "lift") && global.frame mod (j.state == "lift" ? 3 : 22) == 0) {
		array_push(g.bubbles, { x: px + 12, y: j.y - 4, big: global.frame mod 5 == 0, t: ja_random() * 6 });
	}

	// Mundo novo
	var leg = ja_leg_at(c, px);
	if (leg.n != g.world) {
		g.world = leg.n;
		g.banner = 130;
	}

	var list = ja_touching(c, j, g.scroll, 0);
	for (var i = 0; i < array_length(list); i++) if (list[i].type == T_GRAPE) ja_take_grape(list[i]);
	list = ja_touching(c, j, g.scroll, j.bubble > 0 ? 9 : 0);
	for (var i = 0; i < array_length(list); i++) {
		var t = list[i];
		if (t.type == T_GRAPE) continue;
		if (j.bubble > 0) ja_smash(t);
		else if (g.safe == 0) { ja_die(t.type == T_ENEMY ? t.name : "obstacle"); return; }
	}
	if (j.dead != "") { ja_die(j.dead); return; }

	// Avisos de quem vem depressa
	var coming = ja_ahead(g.scroll - g.off + VW);
	for (var i = 0; i < array_length(coming); i++) {
		if (!coming[i].alerted) { coming[i].alerted = true; ja_sound("alert"); }
	}
	ja_move_camera();
}

// Pombos e espadartes que ainda não se veem mas estão a chegar
function ja_ahead(right) {
	var g = G;
	var list = g.course.things;
	var count = array_length(list);
	var out = [];
	for (var i = ja_first_at(list, g.scroll, count); i < count && list[i].x < g.scroll + 760; i++) {
		var e = list[i];
		if (e.type != T_ENEMY || e.gone || (e.name != "pidgeon" && e.name != "fish1")) continue;
		var wait = (ja_enemy_x(e, g.scroll + JULIA_X) - 16 - right) / (g.v * (1 + e.ratio));
		if (wait > 0 && wait < 50) array_push(out, e);
	}
	return out;
}

// A câmara acompanha a Julia ao mergulhar e ao subir, com arranque e travagem suaves
function ja_move_camera() {
	var g = G;
	var j = g.j;
	var top = ja_land_top();
	var sea = ja_leg_at(g.course, g.scroll + j.x).sea;
	if (j.state == "lift") g.leaving = true;
	else if (!sea) g.leaving = false;
	// Só começa a descer quando a Julia já vai a cair para a água, e não volta atrás
	var wet = sea && !g.leaving && (j.state == "swim" || (j.coyote == 0 && !j.ground && j.vy >= 0 && j.y > GROUND - 30));
	var goal = wet ? SEA : top;
	// Ao sair da água sobe com a Julia, para já se ver a margem quando ela salta
	if (j.state == "lift") {
		goal = min(g.cam, ja_mix(SEA, top, ja_smooth((g.scroll + j.x - j.lift_x) / (j.lift_to - j.lift_x) * 1.12)));
		goal = max(goal, j.y + 34 - VH);
		g.cam_v = goal - g.cam;
		g.cam = goal;
		return;
	}
	var want = ja_clamp((goal - g.cam) * 0.1, -6.5, 6.5);
	g.cam_v += (want - g.cam_v) * 0.16;
	g.cam += g.cam_v;
	if (abs(goal - g.cam) < 0.4 && abs(g.cam_v) < 0.2) { g.cam = goal; g.cam_v = 0; }
	g.cam = ja_clamp(g.cam, top, SEA);
	// Nunca sai do ecrã
	if (j.y + 22 > g.cam + VH) g.cam = min(SEA, j.y + 22 - VH);
	if (j.y - 18 < g.cam && g.cam > top) g.cam = max(top, j.y - 18);
}

function ja_take_grape(t) {
	var g = G;
	t.gone = true;
	g.grapes++;
	array_push(g.pops, { x: t.x, y: t.y, f: 0 });
	// Com a bolha à volta as uvas dão pontos, mas a barra só volta a encher depois
	var full = false;
	if (g.j.bubble == 0 && g.charge < GRAPES_TO_POWER) {
		g.charge++;
		full = g.charge == GRAPES_TO_POWER;
	}
	ja_sound(full ? "full" : "grape");
}

function ja_smash(t) {
	t.gone = true;
	var ax = t.x;
	var ay = t.y - 8;
	if (t.type == T_ENEMY) {
		ax = ja_enemy_x(t, G.scroll + JULIA_X);
		ay = ja_enemy_y(t, G.scroll + JULIA_X);
	}
	ja_burst(ax, ay, 14, global.scraps[$ t.type == T_ENEMY ? t.name : t.world], 2.4, 0.09, -1);
	ja_sound("pop");
}

function ja_use_bubble() {
	var g = G;
	if (global.screen != "game" || g.dead > 0 || g.paused || g.resume > 0 || g.charge < GRAPES_TO_POWER || g.j.bubble > 0) return;
	g.charge = 0;
	g.j.bubble = BUBBLE_TIME;
	g.bubble_frame = 0;
	ja_sound("bubble");
}

function ja_die(why) {
	var g = G;
	var j = g.j;
	g.dead = 1;
	g.why = why;
	g.freeze = 5;
	g.flash = 6;
	g.shake = 5;
	j.wet = j.state == "swim" || j.state == "lift";
	j.vy = why == "hole" ? 0 : (j.wet ? -1.5 : -4.2);
	g.points = ja_points();
	SV.runs++;
	if (g.points > SV.record) SV.record = g.points;
	ja_store();
	ja_burst(g.scroll + j.x, j.y, 12, [0xdb3ffd, 0xffffff, 0xb335cc], 2.2, 0.05, -0.5);
	ja_sound("hit");
}

function ja_step_dead() {
	var g = G;
	var j = g.j;
	g.dead++;
	g.v *= 0.92;
	g.scroll += g.v;
	j.vy += j.wet ? 0.03 : 0.22;
	j.y += j.vy;
	g.angle += j.wet ? 2 : 6;
	if (g.dead < 45) return;
	g.fin++;
	if (g.fin > 30 && g.fin < 75 && g.fin mod 5 == 0 && g.points > 0) ja_sound("tap");
	if (g.fin == 80 && g.points > g.old_record) ja_sound("record");
}

function ja_set_pause(on) {
	var g = G;
	if (global.screen != "game" || g.dead > 0 || on == g.paused) return;
	g.paused = on;
	global.key_up = false;
	global.key_down = false;
	g.jump = false;
	g.drop = false;
	g.resume = on ? 0 : 75;
}

function ja_toggle_sound() {
	SV.sound = !SV.sound;
	ja_store();
	if (SV.sound) ja_sound("tap");
}

// ---------- Pontinhos ----------

function ja_burst(px, py, n, colors, vel, grv, up) {
	for (var i = 0; i < n; i++) {
		var a = (i + ja_random()) / n * pi * 2;
		var v = vel * (0.4 + ja_random() * 0.6);
		array_push(G.bits, { x: px, y: py, vx: cos(a) * v, vy: sin(a) * v + up, grv: grv, life: 20 + ja_random() * 18,
			color: ja_rgb(colors[i mod array_length(colors)]), size: (i mod 3 != 0) ? 2 : 1 });
	}
}

function ja_dust(px, py) {
	var colors = ja_leg_at(G.course, px).world == "florest" ? [0x5ac54f, 0x33984b] : [0xfac67d, 0xedab50];
	for (var i = 0; i < 5; i++) {
		var bx = px - 6 + ja_random() * 8;
		var vx = -0.3 - ja_random();
		var vy = -ja_random() * 0.8;
		array_push(G.bits, { x: bx, y: py - 1, vx: vx, vy: vy, grv: 0.05, life: 10 + ja_random() * 8, color: ja_rgb(colors[i mod 2]), size: 2 });
	}
}

function ja_step_bits() {
	var g = G;
	var keep = [];
	for (var i = 0; i < array_length(g.bits); i++) {
		var b = g.bits[i];
		b.x += b.vx;
		b.y += b.vy;
		b.vy += b.grv;
		b.vx *= 0.97;
		b.life--;
		if (b.life > 0) array_push(keep, b);
	}
	g.bits = keep;
	keep = [];
	for (var i = 0; i < array_length(g.pops); i++) {
		g.pops[i].f += 0.5;
		if (g.pops[i].f < 16) array_push(keep, g.pops[i]);
	}
	g.pops = keep;
	keep = [];
	for (var i = 0; i < array_length(g.splashes); i++) {
		g.splashes[i].f += 0.22;
		if (g.splashes[i].f < 6) array_push(keep, g.splashes[i]);
	}
	g.splashes = keep;
	keep = [];
	for (var i = 0; i < array_length(g.bubbles); i++) {
		var b = g.bubbles[i];
		b.y -= 0.7;
		b.t += 0.12;
		b.x += sin(b.t) * 0.3;
		if (b.y > SEA + 2 && b.x > g.scroll - 200) array_push(keep, b);
	}
	g.bubbles = keep;
}
