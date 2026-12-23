// Sons e música. Vêm com o jogo como sons do GameMaker: os efeitos são feitos por tools/sons.py e as músicas
// por tools/musica.py.

function ja_sounds_init() {
	global.snd = {
		jump: snd_jump, land: snd_land, grape: snd_grape, full: snd_full, bubble: snd_bubble, pop: snd_pop, bounce: snd_bounce,
		splash: snd_splash, alert: snd_alert, hit: snd_hit, record: snd_record, tap: snd_tap, count: snd_count,
		musica_menu: snd_musica_menu, musica_desert: snd_musica_desert, musica_ocean: snd_musica_ocean, musica_florest: snd_musica_florest
	};
}

function ja_sound(name) {
	if (SV.sound && global.lcg == 0 && variable_struct_exists(global.snd, name)) audio_play_sound(global.snd[$ name], 1, false);
}

// A música do ecrã em que se está; na pausa e no fim da partida cala-se
function ja_music() {
	if (global.lcg != 0) return;
	// No browser o som só existe depois do primeiro toque; nos outros aparelhos está sempre pronto
	if (os_browser != browser_not_a_browser && !audio_system_is_initialised()) return;
	var name = "";
	if (SV.sound && !os_is_paused()) {
		if (global.screen == "home") name = "menu";
		else if (!G.paused && G.dead == 0) name = G.course.legs[max(0, G.world)].world;
	}
	if (name == global.song) return;
	if (global.playing != -1) audio_stop_sound(global.playing);
	global.playing = -1;
	global.song = name;
	if (name != "" && variable_struct_exists(global.snd, "musica_" + name)) global.playing = audio_play_sound(global.snd[$ "musica_" + name], 2, true, 0.55);
}
