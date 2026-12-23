// Julia's Adventures. Medidas do jogo: 232 de altura, entre 412 e 560 de largura, 60 passos por
// segundo. O mar é o andar de baixo: fica 232 pixels mais abaixo e a câmara desce até lá.

#macro VIEW_H 232
#macro MIN_W 412
#macro MAX_W 560
#macro TILE 32
#macro STEP 16           // altura de um degrau
#macro GROUND 209        // linha dos pés no nível 0
#macro SEA 232           // superfície da água
#macro JULIA_X 64
#macro GRAVITY 0.25
#macro JUMP 4
#macro AIR 32            // passos que dura um salto no mesmo nível
#macro SWIM 3
#macro COYOTE 5          // passos em que ainda se salta depois de sair da borda
#macro BUFFER 8          // passos em que se lembra um toque dado cedo demais
#macro BUBBLE_TIME 480
#macro GRAPES_TO_POWER 10
#macro LAST_SPEED 9
#macro NONE -100000      // sem chão
#macro HOLE -1           // nível de um bloco que é buraco
#macro BEYOND -2         // nível de um bloco que ainda não existe

#macro T_OBSTACLE 0
#macro T_ENEMY 1
#macro T_GRAPE 2
#macro T_DECOR 3

#macro G global.game
#macro SV global.save
#macro VW global.view_w      // largura visível, em pixels do jogo
#macro VH global.view_h      // altura visível
#macro BELOW global.below    // terra a mais, em ecrãs altos

function ja_init() {
	global.browser = os_browser != browser_not_a_browser;
	// As comparações têm de ser exatas, como na web: com a folga habitual do GameMaker, uma Julia
	// encostada a um degrau morria um passo mais tarde
	math_set_epsilon(0.000000000000001);
	game_set_speed(60, gamespeed_fps);
	global.worlds = ["desert", "ocean", "florest", "ocean"];
	global.world_names = { desert: "Deserto", ocean: "Oceano", florest: "Floresta" };
	global.themes = { desert: 0, florest: 1, ocean: 2 };
	global.speeds = [2, 2.25, 2.5, 2.75, 3, 3.25, 3.45, 3.65, 3.85, 4]; // o último é o limite

	// Caixas de choque, a contar do centro do desenho: esquerda, cima, direita, baixo
	global.body_land = [-5, -11, 5, 13];
	global.body_swim = [-11, -5, 11, 6];
	global.grape_box = [-11, -11, 11, 11];
	global.obstacles = {
		desert: [[-4, -14, 4, 0], [-4, -20, 4, 0], [-4, -16, 8, 0], [-5, -20, 6, 0]],
		florest: [[-6, -15, 6, 0], [-6, -17, 6, 0], [-6, -20, 6, 0], [-6, -15, 6, 0]],
		ocean: [[-5, -17, 5, 0], [-7, -13, 7, 0], [-8, -13, 8, 0], [-5, -23, 6, 0]],
	};
	// ratio: quanto andam mais do que o chão. Com isso sabe-se ao certo onde se cruzam com a Julia
	global.enemies = {
		pidgeon: { ratio: 0.5, box: [-7, -3, 6, 5], art: [-13, -9, 13, 9] },
		fish1: { ratio: 0.9, box: [-28, -7, 28, 9], art: [-37, -17, 37, 18] },
		fish2: { ratio: 0.4, box: [-15, -8, 16, 12], art: [-23, -15, 24, 15] },
		fish3: { ratio: 0.5, box: [-26, -11, 6, 12], art: [-30, -19, 31, 20] },
		fish4: { ratio: 0.15, box: [-14, -11, 14, 12], art: [-16, -13, 17, 14] },
	};
	// Cores dos bocados que saltam quando a bolha parte alguma coisa
	global.scraps = {
		desert: [0x33984b, 0x5ac54f, 0x1e6f50], florest: [0x8a4836, 0x5d2c28, 0xb4b4b4], ocean: [0xdb3ffd, 0xffa214, 0x33984b],
		pidgeon: [0x5d5d5d, 0x858585, 0xb4b4b4], fish1: [0xe07438, 0xffa214, 0xc64524], fish2: [0xdb3ffd, 0x93388f, 0xffffff],
		fish3: [0x8a4836, 0xbf6f4a, 0x5d2c28], fish4: [0x33984b, 0x5ac54f, 0xffffff],
	};
	global.jag = [2, 0, 1, 3, 1, 0, 2, 1, 0, 3, 1, 2, 0, 1, 2, 1];
	// A altura do monte de areia encostado à parede, coluna a coluna a partir dela
	global.heap = [14, 12, 10, 9, 8, 7, 6, 5, 4, 4, 3, 3, 2, 2, 1, 1];
	// O tamanho do botão do especial nos primeiros passos: cresce, passa um pouco e assenta
	global.pop = [0.3, 0.5, 0.7, 0.9, 1.05, 1.15, 1.2, 1.2, 1.15, 1.1, 1.05, 1, 1, 1];
	global.buttons = ["play", "sound", "pause", "resume", "restart", "sound2", "leave", "again", "home"];

	global.screen = "home";
	global.frame = 0;
	global.home_scroll = 0;
	global.fade = undefined;     // círculo que fecha e abre entre ecrãs
	global.game = undefined;
	global.pending = undefined;  // botão largado, à espera de se ver afundar
	global.fingers = array_create(5, ""); // o que cada dedo está a carregar
	global.pressed = array_create(5, false);
	global.key_up = false;
	global.key_down = false;
	global.touch = os_type == os_android || os_type == os_ios || (global.browser && ja_browser_touch() == 1);
	// Em ecrãs de toque o GameMaker conta dois toques seguidos como um clique do botão direito: o segundo
	// toque não chegava ao jogo como toque. Desligado, cada toque é um toque
	device_mouse_dbclick_enable(false);
	global.upright = false;
	global.waves = array_create(60, -1); // as imagens da onda do mar, feitas à medida que são precisas
	global.wave_next = 0;

	global.surf = -1; // a folha de pixels do jogo
	global.big = -1;  // a folha ampliada até ao número inteiro de vezes do ecrã, quando a folha é mais pequena do que isso
	global.fine = 1;  // quantas vezes a folha é maior do que a vista
	global.cap = 3;   // o máximo de vezes; desce sozinho num aparelho que não aguente as 60 imagens por segundo
	global.lag_t = 0;
	global.lag_n = 0;
	global.slow = 0;
	global.times = 1;
	global.view_w = MIN_W;
	global.view_h = VIEW_H;
	global.below = 0;
	global.zoom = 1;
	global.ox = 0;
	global.oy = 0;
	global.win_w = 0;
	global.win_h = 0;
	global.sx = 0; // desvio do abanão
	global.sy = 0;
	global.alpha = 1;
	ja_sounds_init();
	global.song = "";
	global.playing = -1;

	ja_test_find();
	global.asked_seed = ja_test_number("JA_SEMENTE", -1);
	global.lcg = global.test != "" ? 12345 : 0;
	global.t_done = false;
	global.t_warm = 10;
	if (global.test == "") randomize();
	ja_art_init();
	ja_load();
	ja_resize();
}

// O tamanho do sítio onde o jogo se desenha: a janela, ou a página no browser
// Quantos pixels do ecrã tem cada pixel da página do browser (fora do browser, 1)
function ja_ratio() {
	return global.browser ? max(1, ja_browser_ratio()) : 1;
}

// No browser conta em pixels do ecrã e não da página, para o desenho ficar nítido nos telemóveis
function ja_screen_w() {
	return global.browser ? floor(browser_width * ja_ratio()) : window_get_width();
}

function ja_screen_h() {
	return global.browser ? floor(browser_height * ja_ratio()) : window_get_height();
}

// Cores escritas como na web (0xRRGGBB); o GameMaker guarda-as ao contrário
function ja_rgb(c) {
	return (c mod 256) * 65536 + (floor(c / 256) mod 256) * 256 + floor(c / 65536);
}

// Arredonda como a versão web: as metades sobem
function ja_round(v) {
	return floor(v + 0.5);
}

function ja_clamp(v, a, b) {
	return max(a, min(b, v));
}

function ja_mix(a, b, t) {
	return a + (b - a) * t;
}

function ja_smooth(t) {
	t = ja_clamp(t, 0, 1);
	return t * t * (3 - 2 * t);
}

// Um número ao acaso entre 0 e 1, para o que é só enfeite. Nos testes sai de uma sequência
// conhecida, para se poder repetir a mesma partida.
function ja_random() {
	if (global.lcg == 0) return random(1);
	global.lcg = (global.lcg * 16807) mod 2147483647;
	return global.lcg / 2147483647;
}

// ---------- Guardado ----------

function ja_load() {
	global.save = { record: 0, sound: true, runs: 0 };
	if (global.lcg != 0 || !file_exists("save.json")) return;
	try {
		var file = file_text_open_read("save.json");
		var old = json_parse(file_text_read_string(file));
		file_text_close(file);
		if (is_numeric(old[$ "record"])) SV.record = old.record;
		if (is_numeric(old[$ "runs"])) SV.runs = old.runs;
		if (is_bool(old[$ "sound"])) SV.sound = old.sound;
	} catch (problem) {
		// com o ficheiro estragado começa-se do zero
	}
}

function ja_store() {
	if (global.lcg != 0) return; // os testes não mexem no progresso
	var file = file_text_open_write("save.json");
	file_text_write_string(file, json_stringify(SV));
	file_text_close(file);
}
