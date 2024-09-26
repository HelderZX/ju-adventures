if(scr_path(global.vel)) instance_destroy();

var _xx = x;
if(instance_exists(obj_player)){
	_xx = obj_player.x;
}
	
x = lerp(x, _xx, 0.2);

if(image_index > image_number - 1){
	instance_destroy(self);
}