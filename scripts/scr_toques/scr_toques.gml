// Botões, toques, teclado e o tamanho do ecrã.

function ja_in_pause() {
	return global.screen == "game" && G.paused;
}

function ja_can_bubble() {
	return G.charge >= GRAPES_TO_POWER && G.j.bubble == 0;
}

// Quando aparece cada botão, onde está, que desenho usa e o que faz
function ja_button_on(name) {
	switch (name) {
		case "play": case "sound": return global.screen == "home";
		case "pause": return global.screen == "game" && G.dead == 0 && !G.paused && G.resume == 0;
		case "resume": case "restart": case "sound2": case "leave": return ja_in_pause();
		case "again": case "home": return ja_is_over();
	}
	return false;
}

function ja_button_at(name) {
	switch (name) {
		case "play": return [ja_mid(80), ja_home_y() + 160];
		case "sound": return [VW - 36, 8];
		case "pause": return [VW - 36, 8];
		case "resume": return [ja_mid(112), ja_panel_y() + 46];
		case "restart": return [ja_mid(190) + 29, ja_panel_y() + 92];
		case "sound2": return [ja_mid(190) + 80, ja_panel_y() + 92];
		case "leave": return [ja_mid(190) + 131, ja_panel_y() + 92];
		case "again": return [ja_mid(210) + 18, ja_panel_y() + 98];
		case "home": return [ja_mid(210) + 160, ja_panel_y() + 98];
	}
	return [0, 0];
}

function ja_button_art(name) {
	switch (name) {
		case "play": return "small";
		case "sound": case "sound2": return SV.sound ? "sound" : "mute";
		case "pause": return "pause";
		case "resume": case "again": return "wide";
		case "restart": return "again";
	}
	return "home";
}

function ja_button_label(name) {
	switch (name) {
		case "play": return "Jogar";
		case "resume": return "Continuar";
		case "again": return "Jogar outra vez";
	}
	return "";
}

function ja_button_run(name) {
	switch (name) {
		case "play": case "restart": case "again": ja_go_to("game"); break;
		case "sound": case "sound2": ja_toggle_sound(); break;
		case "pause": ja_set_pause(true); break;
		case "resume": ja_set_pause(false); break;
		case "leave": case "home": ja_go_to("home"); break;
	}
}

// O botão que está debaixo de um ponto, ou "" se não houver
function ja_button_under(px, py) {
	for (var i = 0; i < array_length(global.buttons); i++) {
		var name = global.buttons[i];
		if (!ja_button_on(name)) continue;
		var at = ja_button_at(name);
		var a = global.art[$ "button_" + ja_button_art(name)];
		if (px > at[0] - 6 && px < at[0] + a.w + 6 && py > at[1] - 5 && py < at[1] + a.h + 5) return name;
	}
	return "";
}

// Cada metade do ecrã é um botão: não é preciso acertar no desenho
function ja_zone_under(px, py) {
	if (ja_can_bubble() && point_distance(px, py, VW - 64 + 28, VH - 124 + 28) < 33) return "bubble";
	return px < VW * 0.4 ? "down" : "up";
}

function ja_playing() {
	return global.screen == "game" && G.dead == 0 && !G.paused && G.resume == 0 && !is_struct(global.fade);
}

function ja_press(name) {
	if (!ja_playing()) return;
	if (name == "up") G.jump = true;
	if (name == "down") G.drop = true;
	if (name == "bubble") ja_use_bubble();
}

// Botão "voltar": devolve false quando é para sair do jogo
function ja_back() {
	if (is_struct(global.fade)) return true;
	if (global.screen == "home") return false;
	if (G.dead > 0 || G.paused) ja_go_to("home");
	else ja_set_pause(true);
	return true;
}

function ja_pointer(d) {
	var px = (device_mouse_x_to_gui(d) - global.ox) / global.zoom;
	var py = (device_mouse_y_to_gui(d) - global.oy) / global.zoom;
	var left = device_mouse_check_button(d, mb_left);
	var right = d == 0 && !global.touch && device_mouse_check_button(d, mb_right);
	var now = global.fingers[d];
	if (now == "" && !global.pressed[d] && (left || right)) {
		var b = ja_button_under(px, py);
		if (b != "") global.fingers[d] = b;
		else if (ja_playing()) {
			var name = global.touch ? ja_zone_under(px, py) : (right ? "down" : "up");
			global.fingers[d] = name;
			ja_press(name);
		}
	} else if (now != "" && (left || right)) {
		// Escorregar o dedo de um lado para o outro troca de botão
		if (global.touch && (now == "up" || now == "down") && ja_playing()) {
			var zone = ja_zone_under(px, py);
			if (zone != now && zone != "bubble") {
				global.fingers[d] = zone;
				ja_press(zone);
			}
		}
	} else if (now != "") {
		global.fingers[d] = "";
		if (now != "up" && now != "down" && now != "bubble" && !is_struct(global.fade) && ja_button_under(px, py) == now) {
			global.pending = { name: now, left: 5 };
			ja_sound("tap");
		}
	}
	global.pressed[d] = left || right;
}

function ja_input() {
	for (var d = 0; d < 5; d++) ja_pointer(d);

	if (!keyboard_check(vk_space) && !keyboard_check(vk_up) && !keyboard_check(ord("W"))) global.key_up = false;
	if (!keyboard_check(vk_down) && !keyboard_check(ord("S"))) global.key_down = false;
	var moving = is_struct(global.fade);
	var ok = keyboard_check_pressed(vk_space) || keyboard_check_pressed(vk_enter);
	var up = keyboard_check_pressed(vk_space) || keyboard_check_pressed(vk_up) || keyboard_check_pressed(ord("W"));
	var down = keyboard_check_pressed(vk_down) || keyboard_check_pressed(ord("S"));
	var bubble = keyboard_check_pressed(ord("E")) || keyboard_check_pressed(vk_shift);

	if (keyboard_check_pressed(ord("M"))) ja_toggle_sound();
	// Botão "voltar" do telemóvel: no início, sai do jogo
	if (os_type == os_android && keyboard_check_pressed(vk_backspace)) { if (!ja_back()) game_end(); }
	else if (moving) { }
	else if (global.screen == "home") { if (ok) global.pending = { name: "play", left: 5 }; }
	else if (keyboard_check_pressed(vk_escape) || keyboard_check_pressed(ord("P"))) {
		if (ja_is_over()) ja_go_to("home");
		else ja_set_pause(!G.paused);
	}
	else if (ja_is_over()) { if (ok || keyboard_check_pressed(ord("R"))) global.pending = { name: "again", left: 5 }; }
	else if (G.paused) { if (ok) global.pending = { name: "resume", left: 5 }; }
	else {
		if (up) { global.key_up = true; ja_press("up"); }
		if (down) { global.key_down = true; ja_press("down"); }
		if (bubble) ja_press("bubble");
	}

	// Sair da aplicação a meio de uma partida deixa-a em pausa
	if ((os_is_paused() || !window_has_focus()) && global.screen == "game") {
		global.fingers = array_create(5, "");
		ja_set_pause(true);
	}
}

// A altura do ecrã mostra sempre os 232 pixels do jogo; em ecrãs largos vê-se mais caminho, até 560,
// e em ecrãs mais quadrados vê-se mais céu e mais terra, até 330 de altura.
function ja_resize() {
	var w = window_get_width();
	var h = window_get_height();
	if (w <= 0 || h <= 0) return;
	global.win_w = w;
	global.win_h = h;
	global.upright = h > w * 1.15 && w < 700;
	var s = h / VIEW_H;
	if (w / s < MIN_W) s = w / MIN_W;
	VW = min(MAX_W, ceil(w / s));
	VH = global.upright ? ceil(h / s) : min(330, ceil(h / s));
	BELOW = ja_round(min(40, (VH - VIEW_H) * 0.4));
	global.zoom = s;
	global.times = max(1, ceil(s - 0.05));
	global.ox = floor((w - VW * s) / 2);
	global.oy = floor((h - VH * s) / 2);
	if (surface_exists(global.surf)) surface_free(global.surf);
	if (surface_exists(global.big)) surface_free(global.big);
	global.surf = -1;
	global.big = -1;
	display_set_gui_maximise(1, 1, 0, 0);
	if (is_struct(G)) {
		G.off = ja_offset();
		if (G.dead == 0) G.cam = ja_clamp(G.cam < SEA ? ja_land_top() : SEA, ja_land_top(), SEA);
	}
	if (global.upright && is_struct(G)) ja_set_pause(true);
}
