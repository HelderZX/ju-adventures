var full = global.power_grapes >= obj_controller.grapes_to_power;
var index = 0;

if(full){
	index = bar_levels;
}else index = (global.power_grapes * bar_levels) / max_grapes;

draw_sprite_ext(spr_scoreboard_bar, index, x, y, 2, 2, 0, c_white, 1);
draw_self();

if(full){
	if(frame >= sprite_get_number(spr_scoreboard_bar_full) - 1){
		draw_sprite_ext(spr_scoreboard_bar_full, frame, x, y, 2, 2, 0, c_white, 1);
	}
	frame += .2;
}

draw_set_color(text_color);
draw_set_font(fnt_hud);
draw_text(x + 68 * scale, y + 21 * scale, global.current_points);
draw_text(x + 68 * scale, y + 74 * scale, global.grapes);
draw_set_color(c_white);