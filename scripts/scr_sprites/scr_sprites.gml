// Feito por tools/gamemaker.py a partir dos desenhos: não editar à mão.

#macro VERSION 8

function ja_art_init() {
	global.art = {};
	ja_art_add("alert", spr_alert);
	ja_art_add("bg2", spr_bg2);
	ja_art_add("bg2_1", spr_bg2_1);
	ja_art_add("bg2_back", spr_bg2_back);
	ja_art_add("bg2_cover", spr_bg2_cover);
	ja_art_add("bg3", spr_bg3);
	ja_art_add("bg3_1", spr_bg3_1);
	ja_art_add("bg3_back", spr_bg3_back);
	ja_art_add("bg3_bubbles", spr_bg3_bubbles);
	ja_art_add("bg3_shine1", spr_bg3_shine1);
	ja_art_add("bubble", spr_bubble);
	ja_art_add("bubble_bright", spr_bubble_bright);
	ja_art_add("bubble_colors", spr_bubble_colors);
	ja_art_add("buried_desert0", spr_buried_desert0);
	ja_art_add("buried_desert1", spr_buried_desert1);
	ja_art_add("buried_desert2", spr_buried_desert2);
	ja_art_add("buried_desert3", spr_buried_desert3);
	ja_art_add("buried_florest0", spr_buried_florest0);
	ja_art_add("buried_florest1", spr_buried_florest1);
	ja_art_add("buried_florest2", spr_buried_florest2);
	ja_art_add("buried_florest3", spr_buried_florest3);
	ja_art_add("button_again", spr_button_again);
	ja_art_add("button_home", spr_button_home);
	ja_art_add("button_mute", spr_button_mute);
	ja_art_add("button_pause", spr_button_pause);
	ja_art_add("button_small", spr_button_small);
	ja_art_add("button_sound", spr_button_sound);
	ja_art_add("button_wide", spr_button_wide);
	ja_art_add("decor_desert0", spr_decor_desert0);
	ja_art_add("decor_desert1", spr_decor_desert1);
	ja_art_add("decor_florest0", spr_decor_florest0);
	ja_art_add("decor_florest1", spr_decor_florest1);
	ja_art_add("decor_florest2", spr_decor_florest2);
	ja_art_add("decor_florest3", spr_decor_florest3);
	ja_art_add("decor_ocean0", spr_decor_ocean0);
	ja_art_add("decor_ocean1", spr_decor_ocean1);
	ja_art_add("decor_ocean2", spr_decor_ocean2);
	ja_art_add("decor_ocean3", spr_decor_ocean3);
	ja_art_add("deep_desert_l", spr_deep_desert_l);
	ja_art_add("deep_desert_r", spr_deep_desert_r);
	ja_art_add("deep_florest_l", spr_deep_florest_l);
	ja_art_add("deep_florest_r", spr_deep_florest_r);
	ja_art_add("deep_ocean_l", spr_deep_ocean_l);
	ja_art_add("deep_ocean_r", spr_deep_ocean_r);
	ja_art_add("fish1", spr_fish1);
	ja_art_add("fish2", spr_fish2);
	ja_art_add("fish3", spr_fish3);
	ja_art_add("fish4", spr_fish4);
	ja_art_add("font_big", spr_font_big);
	ja_art_add("font_gold", spr_font_gold);
	ja_art_add("font_soft", spr_font_soft);
	ja_art_add("font_white", spr_font_white);
	ja_art_add("forest_back", spr_forest_back);
	ja_art_add("forest_cover", spr_forest_cover);
	ja_art_add("forest_far", spr_forest_far);
	ja_art_add("forest_mid", spr_forest_mid);
	ja_art_add("forest_near", spr_forest_near);
	ja_art_add("forest_rays", spr_forest_rays);
	ja_art_add("grape", spr_grape);
	ja_art_add("grapeDestroy", spr_grapeDestroy);
	ja_art_add("ground_desert_l", spr_ground_desert_l);
	ja_art_add("ground_desert_r", spr_ground_desert_r);
	ja_art_add("ground_florest_l", spr_ground_florest_l);
	ja_art_add("ground_florest_r", spr_ground_florest_r);
	ja_art_add("ground_ocean_l", spr_ground_ocean_l);
	ja_art_add("ground_ocean_r", spr_ground_ocean_r);
	ja_art_add("hud", spr_hud);
	ja_art_add("logo", spr_logo);
	ja_art_add("menu_sky", spr_menu_sky);
	ja_art_add("obstacle_desert1", spr_obstacle_desert1);
	ja_art_add("obstacle_desert2", spr_obstacle_desert2);
	ja_art_add("obstacle_desert3", spr_obstacle_desert3);
	ja_art_add("obstacle_desert4", spr_obstacle_desert4);
	ja_art_add("obstacle_florest1", spr_obstacle_florest1);
	ja_art_add("obstacle_florest2", spr_obstacle_florest2);
	ja_art_add("obstacle_florest3", spr_obstacle_florest3);
	ja_art_add("obstacle_florest4", spr_obstacle_florest4);
	ja_art_add("obstacle_ocean1", spr_obstacle_ocean1);
	ja_art_add("obstacle_ocean2", spr_obstacle_ocean2);
	ja_art_add("obstacle_ocean3", spr_obstacle_ocean3);
	ja_art_add("obstacle_ocean4", spr_obstacle_ocean4);
	ja_art_add("panel", spr_panel);
	ja_art_add("pidgeon", spr_pidgeon);
	ja_art_add("pixel", spr_pixel);
	ja_art_add("player_jump", spr_player_jump);
	ja_art_add("player_run", spr_player_run);
	ja_art_add("player_swim", spr_player_swim);
	ja_art_add("player_swim_turn", spr_player_swim_turn);
	ja_art_add("scoreboard_bar", spr_scoreboard_bar);
	ja_art_add("scoreboard_bar_full", spr_scoreboard_bar_full);
	ja_art_add("splash", spr_splash);
	ja_art_add("touch_bubble", spr_touch_bubble);
	ja_art_add("touch_down", spr_touch_down);
	ja_art_add("touch_up", spr_touch_up);
	ja_art_add("wave", spr_wave);
	ja_art_add("wave_light", spr_wave_light);
	// Cada letra: o quadro no desenho das letras e a largura
	global.letters = {};
	global.letters[$ "c97"] = [0, 4];  // a
	global.letters[$ "c98"] = [1, 4];  // b
	global.letters[$ "c99"] = [2, 4];  // c
	global.letters[$ "c100"] = [3, 4];  // d
	global.letters[$ "c101"] = [4, 4];  // e
	global.letters[$ "c102"] = [5, 3];  // f
	global.letters[$ "c103"] = [6, 4];  // g
	global.letters[$ "c104"] = [7, 4];  // h
	global.letters[$ "c105"] = [8, 1];  // i
	global.letters[$ "c106"] = [9, 2];  // j
	global.letters[$ "c107"] = [10, 4];  // k
	global.letters[$ "c108"] = [11, 1];  // l
	global.letters[$ "c109"] = [12, 5];  // m
	global.letters[$ "c110"] = [13, 4];  // n
	global.letters[$ "c111"] = [14, 4];  // o
	global.letters[$ "c112"] = [15, 4];  // p
	global.letters[$ "c113"] = [16, 4];  // q
	global.letters[$ "c114"] = [17, 3];  // r
	global.letters[$ "c115"] = [18, 4];  // s
	global.letters[$ "c116"] = [19, 3];  // t
	global.letters[$ "c117"] = [20, 4];  // u
	global.letters[$ "c118"] = [21, 5];  // v
	global.letters[$ "c120"] = [22, 4];  // x
	global.letters[$ "c122"] = [23, 4];  // z
	global.letters[$ "c119"] = [24, 5];  // w
	global.letters[$ "c121"] = [25, 4];  // y
	global.letters[$ "c65"] = [26, 5];  // A
	global.letters[$ "c66"] = [27, 5];  // B
	global.letters[$ "c67"] = [28, 5];  // C
	global.letters[$ "c68"] = [29, 5];  // D
	global.letters[$ "c69"] = [30, 4];  // E
	global.letters[$ "c70"] = [31, 4];  // F
	global.letters[$ "c74"] = [32, 4];  // J
	global.letters[$ "c77"] = [33, 5];  // M
	global.letters[$ "c78"] = [34, 5];  // N
	global.letters[$ "c79"] = [35, 5];  // O
	global.letters[$ "c80"] = [36, 5];  // P
	global.letters[$ "c82"] = [37, 5];  // R
	global.letters[$ "c83"] = [38, 5];  // S
	global.letters[$ "c84"] = [39, 5];  // T
	global.letters[$ "c85"] = [40, 5];  // U
	global.letters[$ "c86"] = [41, 5];  // V
	global.letters[$ "c71"] = [42, 5];  // G
	global.letters[$ "c76"] = [43, 4];  // L
	global.letters[$ "c48"] = [44, 4];  // 0
	global.letters[$ "c49"] = [45, 2];  // 1
	global.letters[$ "c50"] = [46, 4];  // 2
	global.letters[$ "c51"] = [47, 4];  // 3
	global.letters[$ "c52"] = [48, 4];  // 4
	global.letters[$ "c53"] = [49, 4];  // 5
	global.letters[$ "c54"] = [50, 4];  // 6
	global.letters[$ "c55"] = [51, 4];  // 7
	global.letters[$ "c56"] = [52, 4];  // 8
	global.letters[$ "c57"] = [53, 4];  // 9
	global.letters[$ "c33"] = [54, 1];  // !
	global.letters[$ "c46"] = [55, 1];  // .
	global.letters[$ "c44"] = [56, 2];  // ,
	global.letters[$ "c45"] = [57, 3];  // -
	global.letters[$ "c43"] = [58, 3];  // +
	global.letters[$ "c58"] = [59, 1];  // :
	global.letters[$ "c63"] = [60, 4];  // ?
	global.letters[$ "c225"] = [61, 4];  // á
	global.letters[$ "c224"] = [62, 4];  // à
	global.letters[$ "c227"] = [63, 4];  // ã
	global.letters[$ "c226"] = [64, 4];  // â
	global.letters[$ "c233"] = [65, 4];  // é
	global.letters[$ "c234"] = [66, 4];  // ê
	global.letters[$ "c237"] = [67, 2];  // í
	global.letters[$ "c243"] = [68, 4];  // ó
	global.letters[$ "c245"] = [69, 4];  // õ
	global.letters[$ "c244"] = [70, 4];  // ô
	global.letters[$ "c250"] = [71, 4];  // ú
	global.letters[$ "c231"] = [72, 4];  // ç
}

function ja_art_add(name, spr) {
	global.art[$ name] = { spr: spr, w: sprite_get_width(spr), h: sprite_get_height(spr), n: sprite_get_number(spr),
		ox: sprite_get_xoffset(spr), oy: sprite_get_yoffset(spr) };
}

function ja_art(name) {
	return global.art[$ name];
}

// As letras guardam-se pelo número, que os acentos não servem de nome em todas as plataformas
function ja_letter(ch) {
	return global.letters[$ "c" + string(ord(ch))];
}
