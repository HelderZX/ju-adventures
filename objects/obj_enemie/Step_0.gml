var _vel = global.vel;
if(scr_path(_vel >= 1.5 ? _vel * 1.5 : 2.5)) instance_destroy();

sprite_index = sprites[world][index];

if(alert){
	if(x <= camera_get_view_width(view_camera[0]))
		instance_destroy(alert);
}