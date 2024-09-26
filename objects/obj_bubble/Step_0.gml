
x = father.x;
y = father.y;

time--;

if(time <= 0){
	father.bubble = false;
	instance_destroy(self);
}

var _collision = instance_place(x, y, obj_obstacle);
if(_collision){
	father.bubble = false;
	instance_destroy(_collision);
}
var _pidgeon = instance_place(x, y, obj_enemie)
if(_pidgeon){
	instance_destroy(_pidgeon);
}

image_angle -= global.vel / 4;