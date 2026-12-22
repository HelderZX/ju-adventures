// Sons e música. As notas são feitas por tools/sons.py e vêm com o jogo, na pasta sons.

// Só se preparam quando o som do aparelho está pronto: no browser isso é depois do primeiro toque
function ja_sounds_init() {
	if (global.snd_ready || global.lcg != 0 || !audio_system_is_initialised()) return;
	global.snd_ready = true;
	var names = ["jump", "land", "grape", "full", "bubble", "pop", "bounce", "splash", "alert", "hit", "record", "tap", "count",
		"musica_menu", "musica_desert", "musica_ocean", "musica_florest"];
	for (var i = 0; i < array_length(names); i++) {
		var file = "sons/" + names[i] + ".pcm";
		if (!file_exists(file)) file = names[i] + ".pcm";
		if (!file_exists(file)) continue;
		try {
			var data = buffer_load(file);
			global.snd[$ names[i]] = audio_create_buffer_sound(data, buffer_s16, 22050, 0, buffer_get_size(data), audio_mono);
		} catch (problem) {
			// sem este som joga-se na mesma
		}
	}
}

function ja_sound(name) {
	if (SV.sound && global.lcg == 0 && variable_struct_exists(global.snd, name)) audio_play_sound(global.snd[$ name], 1, false);
}

// A música do ecrã em que se está; na pausa e no fim da partida cala-se
function ja_music() {
	ja_sounds_init();
	var name = "";
	if (SV.sound && global.lcg == 0 && !os_is_paused()) {
		if (global.screen == "home") name = "menu";
		else if (!G.paused && G.dead == 0) name = G.course.legs[max(0, G.world)].world;
	}
	if (name == global.song) return;
	if (global.playing != -1) audio_stop_sound(global.playing);
	global.playing = -1;
	global.song = name;
	if (name != "" && variable_struct_exists(global.snd, "musica_" + name)) global.playing = audio_play_sound(global.snd[$ "musica_" + name], 2, true);
}
