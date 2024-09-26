var _restart = keyboard_check_pressed(ord("R"));

if(_restart) game_restart();
if(!instance_exists(obj_player)){
	global.vel = lerp(global.vel, 0, .05);
}else{
	global.current_points += 1;
	timer++;

	if(keyboard_check(ord("P"))) timer += 4;

	if(timer >= 2000){
		global.level++;
		global.vel += .5;
		world_index++;
		timer = 0;
		var _worlds = array_length(obj_path_spawner.world_order)

		if(world_index > _worlds - 1) world_index = 0;
		obj_path_spawner.world = obj_path_spawner.world_order[world_index];
		obj_path_spawner.version = 0;
		obj_path_spawner.delay = 0;
	}

}
//camera
var _cam_pos_y = camera_get_view_y(view_camera[0]);

if(instance_exists(obj_player)){
	if(!obj_player.dead){
		if(obj_player.y < camera_get_view_height(view_camera[0])) cam_height = 0;
		else cam_height = camera_get_view_height(view_camera[0]);
		camera_set_view_pos(view_camera[0], x, lerp(cam_pos_y, cam_height, 0.2));
		obj_camera.y = cam_height;
	}
}
//Background
var _lay_desert_back = layer_get_id("BackgroundsDesertBack");
var _lay_desert_layer1 = layer_get_id("BackgroundsDesertLayer1");
var _lay_desert_layer2 = layer_get_id("BackgroundsDesertLayer2");
var _lay_desert_layer3 = layer_get_id("BackgroundsDesertLayer3");

var _lay_florest_back = layer_get_id("BackgroundsFlorestBack");

switch(obj_path_spawner.world){
	case 0:
		layer_set_visible(_lay_florest_back, false);
		
		layer_set_visible(_lay_desert_back, true);
		layer_set_visible(_lay_desert_layer1, true);
		layer_set_visible(_lay_desert_layer2, true);
		layer_set_visible(_lay_desert_layer3, true);
	break;
	case 1:
		layer_set_visible(_lay_florest_back, true);
		
		layer_set_visible(_lay_desert_back, false);
		layer_set_visible(_lay_desert_layer1, false);
		layer_set_visible(_lay_desert_layer2, false);
		layer_set_visible(_lay_desert_layer3, false);
	break;
}


	layer_hspeed(_lay_desert_back,	-global.vel / 8)
	layer_hspeed(_lay_florest_back,	-global.vel / 8);
	layer_hspeed(_lay_desert_back,	-global.vel / 10);
	layer_hspeed(_lay_desert_layer1, -global.vel / 12);
	layer_hspeed(_lay_desert_layer2, -global.vel / 14);
	layer_hspeed(_lay_desert_layer3, -global.vel / 16);

//Ocean
var _lay_id = layer_get_id("BackgroundsOceanBubbles"); // Replace Background with the name of the background layer you want to change.
layer_hspeed(_lay_id, -global.vel);