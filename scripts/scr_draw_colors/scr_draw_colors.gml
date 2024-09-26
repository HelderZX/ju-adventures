// Script assets have changed for v2.3.0 see
// https://help.yoyogames.com/hc/en-us/articles/360005277377 for more information
function scr_draw_colors(angle, visibility, index, xx, yy){
	with(obj_player){
		draw_sprite_ext(spr_bubble_colors, index, xx, yy, 1, 1, angle, c_white, visibility);
		draw_self();
	}
}