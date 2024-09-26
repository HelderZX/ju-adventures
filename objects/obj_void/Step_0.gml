var destiny = x <= 32;
on_range = collision_rectangle(x, 0, x - 100, room_height, obj_player, false, true) and x > 32;
if(destiny){
	obj_path_spawner.void = noone;
	instance_destroy(self);
}

if(scr_path(global.vel)) instance_destroy();