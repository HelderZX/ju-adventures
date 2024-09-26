
if(time < initial_time / 4){
	if(visibility >= 1){
		hide = true;
	}
	if(visibility <= 0){
		hide = false;
	}
	if(hide) visibility -= .05;
	else visibility += .05;
}else visibility = 1;

image_alpha = visibility;

scr_draw_colors(image_angle, visibility, image_index, x, y);

draw_sprite_ext(spr_bubble_bright, image_index, x, y, 1, 1, 0, c_white, visibility - .2);
draw_self();