// Verificação sem mãos, ligada pela variável de ambiente JA_TEST. O jogo corre sozinho com sorteio
// fixo, guarda os resultados na pasta de dados do jogo e fecha.
//   JA_TEST=fotos            segue o guião teste_guiao.txt (feito por tools/prova.js) e guarda uma
//                            imagem de cada ecrã e o rasto da partida, passo a passo
//   JA_TEST=fotos,alto       o mesmo numa janela mais quadrada; fotos,comprido: ecrã de telemóvel
//   JA_TEST=fotos,toque      com os botões de toque à vista
//                            (no browser não guarda imagens: pára em cada ecrã, avisa com JA_FOTO e
//                            é o tools/prova.js que fotografa a página)
//   JA_TEST=maratona         partidas seguidas sem desenhar, à procura de erros
//   JA_TEST=percursos        resumo dos percursos gerados, para comparar com os da versão web
// JA_SEMENTE, JA_QUANTOS e JA_MUNDOS escolhem a primeira semente, quantas e quantos mundos.

// O modo de teste vem das variáveis de ambiente. No browser não as há: vem de um ficheiro teste_modo.txt
// posto ao lado do jogo só para os testes, com uma variável por linha (JA_TEST=percursos).
function ja_test_find() {
	global.t_params = {};
	if (global.browser && file_exists("teste_modo.txt")) {
		var file = file_text_open_read("teste_modo.txt");
		while (!file_text_eof(file)) {
			var pair = string_split(file_text_read_string(file), "=");
			file_text_readln(file);
			if (array_length(pair) == 2) global.t_params[$ pair[0]] = pair[1];
		}
		file_text_close(file);
	}
	global.test = ja_test_text("JA_TEST");
}

function ja_test_text(name) {
	if (variable_struct_exists(global.t_params, name)) return global.t_params[$ name];
	return global.browser ? "" : environment_get_variable(name);
}

function ja_test_number(name, fallback) {
	var value = ja_test_text(name);
	return value == "" ? fallback : real(value);
}

function ja_test_start() {
	global.t_tick = 0;
	global.t_since = 0;
	global.t_at = 0;
	global.t_done = false;
	global.t_log = "";
	global.t_script = [];
	global.t_inputs = "";
	global.t_trace = -1;
	global.t_hold = 0;    // imagens à espera, parado, para a página ser fotografada
	global.t_mid = false; // parou a meio de um passo, por causa de uma fotografia
	global.t_paint = false;
	var has = function(word) { return string_pos(word, global.test) > 0; };
	if (has("toque")) global.touch = true;
	if (global.browser) { } // no browser o tamanho é o da página
	else if (has("alto")) window_set_size(1000, 720);
	else if (has("comprido")) window_set_size(1200, 540);
	else window_set_size(1280, 720);
	try {
		if (has("maratona")) ja_test_marathon();
		else if (has("percursos")) ja_test_courses();
		else ja_test_read();
	} catch (problem) {
		ja_test_fail(problem);
	}
}

function ja_test_fail(problem) {
	var file = file_text_open_write("teste_erro.txt");
	file_text_write_string(file, problem.message + "\n" + problem.longMessage + "\n" + string(problem.stacktrace));
	file_text_close(file);
	global.t_done = true;
	game_end();
}

function ja_test_read() {
	var file = file_text_open_read("teste_guiao.txt");
	global.t_inputs = file_text_read_string(file);
	file_text_readln(file);
	while (!file_text_eof(file)) {
		var line = file_text_read_string(file);
		file_text_readln(file);
		if (line != "") array_push(global.t_script, string_split(line, " "));
	}
	file_text_close(file);
	global.t_trace = file_text_open_write("teste_rasto.txt");
}

// Chamado antes de cada passo do jogo
function ja_test_step() {
	if (global.t_done) return;
	var g = G;
	if (!global.t_mid) {
		var line = string(global.t_tick) + " " + global.screen;
		if (is_struct(g)) {
			line += " " + string(g.steps) + " " + string_format(g.scroll, 1, 5) + " " + string_format(g.j.x, 1, 5) + " " + string_format(g.j.y, 1, 5)
				+ " " + string_format(g.cam, 1, 5) + " " + string(g.dead) + " " + string(g.fin) + " " + string(g.grapes) + " " + string(g.charge)
				+ " " + string(g.j.bubble) + " " + string(array_length(g.bits));
		}
		file_text_write_string(global.t_trace, line);
		file_text_writeln(global.t_trace);
		global.t_tick++;
	}
	global.t_mid = false;

	while (global.t_at < array_length(global.t_script)) {
		var cmd = global.t_script[global.t_at];
		var value = real(cmd[1]);
		var ready = false;
		switch (cmd[0]) {
			case "t": ready = global.t_since >= value; break;
			case "s": ready = is_struct(g) && g.steps >= value; break;
			case "fin": ready = is_struct(g) && g.fin >= value; break;
		}
		if (!ready) break;
		global.t_since = 0;
		global.t_at++;
		switch (cmd[2]) {
			case "foto":
				ja_test_shot(cmd[3]);
				if (global.t_hold > 0) { global.t_mid = true; return; }
				break;
			case "botao": global.pending = { name: cmd[3], left: 5 }; break;
			case "pausa": ja_set_pause(cmd[3] == "1"); break;
			case "bolha": ja_press("bubble"); break;
			case "fim": ja_test_end(); return;
		}
		g = G;
	}
	global.t_since++;

	if (ja_playing()) {
		var bits = g.steps < string_length(global.t_inputs) ? ord(string_char_at(global.t_inputs, g.steps + 1)) - 48 : 0;
		global.key_up = (bits & 1) != 0;
		global.key_down = (bits & 2) != 0;
		if ((bits & 4) != 0) g.jump = true;
		if ((bits & 8) != 0) g.drop = true;
	}
}

function ja_test_shot(name) {
	if (global.browser) {
		global.t_hold = 40;
		global.t_paint = true;
		show_debug_message("JA_FOTO " + name);
	} else {
		ja_paint();
		surface_save(global.surf, "teste_" + name + ".png");
	}
	global.t_log += name + " " + string(VW) + "x" + string(VH) + " janela " + string(global.win_w) + "x" + string(global.win_h) + "\n";
}

function ja_test_end() {
	file_text_close(global.t_trace);
	var file = file_text_open_write("teste_fotos.txt");
	file_text_write_string(file, global.t_log);
	file_text_close(file);
	global.t_done = true;
	game_end();
}

// ---------- Maratona ----------

// Um jogador simples: em terra experimenta os próximos passos antes de saltar; no mar segue o canal
function ja_test_play(wild) {
	var g = G;
	var j = g.j;
	global.key_up = false;
	global.key_down = false;
	if (!ja_playing()) return;
	if (ja_can_bubble() && ja_random() < 0.01) ja_press("bubble");
	if (wild) {
		global.key_up = ja_random() < 0.4;
		global.key_down = ja_random() < 0.3;
		if (ja_random() < 0.05) g.jump = true;
		if (ja_random() < 0.03) g.drop = true;
		return;
	}
	var c = g.course;
	var px = g.scroll + j.x;
	var leg = ja_leg_at(c, px);
	if (j.state == "swim") {
		var want = ja_lane_at(leg, px + 14);
		if (j.y > want + 3) global.key_up = true;
		else if (j.y < want - 3) global.key_down = true;
		return;
	}
	if (!j.ground || leg.sea) return;
	// Salta quando, sem saltar, morria nos próximos passos e, a saltar, não
	if (!ja_test_survives(false) && ja_test_survives(true)) g.jump = true;
}

// Joga os próximos passos numa cópia da Julia, sem mexer na partida
function ja_test_survives(jump) {
	var g = G;
	var c = g.course;
	var j = variable_clone(g.j);
	var scroll = g.scroll;
	for (var k = 0; k < 40; k++) {
		var v = ja_speed(c, scroll + JULIA_X);
		scroll += v;
		ja_step_julia(c, j, scroll, v, false, false, k == 0 && jump, false);
		if (j.dead != "") return false;
		if (j.state == "swim") return true;
		var list = ja_touching(c, j, scroll, 0);
		for (var i = 0; i < array_length(list); i++) if (list[i].type != T_GRAPE) return false;
	}
	return true;
}

function ja_test_marathon() {
	var games = ja_test_number("JA_QUANTOS", 300);
	var steps = 0, best = 0, deepest = 0, pauses = 0;
	var causes = {};
	var worlds = [];
	for (var run = 0; run < games; run++) {
		global.asked_seed = run + 1;
		ja_new_game();
		var wild = run mod 5 == 4;
		var n = 0;
		while (!ja_is_over() && n < 40000) {
			ja_test_play(wild);
			// de vez em quando, uma pausa e o regresso
			if (n mod 900 == 500 && G.dead == 0 && G.resume == 0) {
				ja_set_pause(true);
				ja_step();
				ja_set_pause(false);
				pauses++;
			}
			ja_step();
			n++;
		}
		steps += n;
		best = max(best, G.points);
		deepest = max(deepest, G.world);
		var w = max(0, G.world);
		worlds[w] = (w < array_length(worlds) ? worlds[w] : 0) + 1;
		var why = G.why == "" ? "viva" : G.why;
		causes[$ why] = (causes[$ why] ?? 0) + 1;
	}
	var file = file_text_open_write("teste_maratona.txt");
	file_text_write_string(file, "partidas=" + string(games) + " passos=" + string(steps) + " melhor=" + string(best) + " mundo_mais_longe=" + string(deepest + 1)
		+ " pausas=" + string(pauses) + "\nfim_por=" + json_stringify(causes) + "\nmundo_em_que_acabou=" + json_stringify(worlds));
	file_text_close(file);
	global.t_done = true;
	game_end();
}

// ---------- Percursos ----------

function ja_test_hash(h, v) {
	return (h * 31 + v) mod 4294967291;
}

// Uma linha por percurso: blocos, coisas e um resumo de tudo o que foi gerado
function ja_test_courses() {
	var from = ja_test_number("JA_SEMENTE", 1);
	var count = ja_test_number("JA_QUANTOS", 100);
	var legs = ja_test_number("JA_MUNDOS", 12);
	var names = ["pidgeon", "fish1", "fish2", "fish3", "fish4"];
	var file = file_text_open_write("teste_percursos_" + string(from) + ".txt");
	for (var seed = from; seed < from + count; seed++) {
		var c = ja_course(seed);
		while (array_length(c.legs) <= legs) ja_add_leg(c);
		ja_extend(c, c.legs[legs].from * TILE + 900);
		var total = array_length(c.levels);
		var h = 7;
		for (var i = 0; i < total; i++) {
			var p = ja_piece(c, i);
			h = ja_test_hash(h, c.levels[i] + 2);
			h = ja_test_hash(h, (i < array_length(c.stains) && c.stains[i]) ? 1 : 0);
			h = ja_test_hash(h, p == undefined ? 0 : 1 + p.level * 49 + p.l * 7 + p.r);
			if (i mod 9 == 0) h = ja_test_hash(h, floor(ja_speed(c, i * TILE + 5) * 100000));
		}
		var things = c.things;
		var many = array_length(things);
		for (var i = 0; i < many; i++) {
			var t = things[i];
			h = ja_test_hash(h, t.type);
			h = ja_test_hash(h, floor(t.x * 100));
			h = ja_test_hash(h, floor(t.y * 100) + 100000);
			if (t.type == T_ENEMY) {
				h = ja_test_hash(h, array_get_index(names, t.name));
				h = ja_test_hash(h, string_length(t.path));
			} else if (t.type != T_GRAPE) h = ja_test_hash(h, t.kind);
		}
		for (var n = 0; n < array_length(c.legs); n++) {
			var lane = c.legs[n].lane;
			h = ja_test_hash(h, c.legs[n].from);
			for (var i = 0; i < array_length(lane); i++) {
				h = ja_test_hash(h, floor(lane[i][0] * 100));
				h = ja_test_hash(h, floor(lane[i][1] * 100));
			}
		}
		file_text_write_string(file, string(seed) + " " + string(total) + " " + string(many) + " " + string_format(h, 1, 0));
		file_text_writeln(file);
	}
	file_text_close(file);
	global.t_done = true;
	game_end();
}
