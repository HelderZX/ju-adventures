randomize();
//Se o ultimo path criado está a aproximar-se da room, deve ser criado um novo ao seu lado
var create_new_path = current_path.x < 544;

//height_ = keyboard_check(ord("T"));
//version = keyboard_check(ord("Y"));

if(create_new_path) {
	var path_height = 0;
	switch(world){
		case 0: case 1: path_height = camera_get_view_height(view_camera[0]) - current_path.sprite_height;
		break;
		case 2: path_height = (camera_get_view_height(view_camera[0]) * 2) - current_path.sprite_height;
		break;
		default: path_height = camera_get_view_height(view_camera[0]) - current_path.sprite_height;
	}
	
	var new_path = instance_create_layer(
	current_path.x + current_path.sprite_width,
	path_height,
	"Inst_path",
	obj_path);
	
	new_path.father = current_path;
	new_path.grandfather = current_path.father;
	new_path.world = world;
	new_path.height_ = height_;
	new_path.version = version;
	new_path.index = index;
	current_path = new_path;

	var father_world = new_path.father.world;
	var grandfather_world = new_path.grandfather.world;
	
	var father_height_ = new_path.father.height_;
	var grandfather_height_ = new_path.grandfather.height_;
	
	var father_version = new_path.father.version;
	var grandfather_version = new_path.grandfather.version;

	var father_index = new_path.father.index;
	var grandfather_index = new_path.grandfather.index;

	// | top = 0 | mid = 1 | bottom = 2 | underground = 3 |
	if(world == 0 || world == 1){
		if(father_height_ == height_){
			index = 3;
		}
		if(father_height_ + 1 == height_){ // anterior inferior
			index = 1;
		}
		if(father_height_ - 1 == height_){ // anterior superior
			father_index = 4;
			if(grandfather_height_ + 1 == father_height_) father_index = 2;
		}
		if(father_world == 2){
			index = 0;
			father_index = 1;
			if(!void) void = instance_create_layer(new_path.x, new_path.y, "Inst_player", obj_void);
		}
	}
	if(world == 2){
		if(father_world == 0 || father_world == 1){
			father_index = 5;
			index = 3;
		}else{
			index = 3;
		}
		
		var water = instance_create_layer(
		current_path.x,
		camera_get_view_height(view_camera[0]) - current_path.sprite_height,
		"Inst_path",
		obj_water);
	}

	var sprite =		paths[world][height_][version][index];
	var father_sprite = paths[father_world][father_height_][father_version][father_index];

	new_path.sprite_index = sprite;
	new_path.father.sprite_index = father_sprite;
	
	new_path.index = index;
	new_path.height_ = height_;

	new_path.father.world = father_world;
	new_path.grandfather.world = grandfather_world;
	
	new_path.father.height_ = father_height_;
	new_path.grandfather.height_ = grandfather_height_;

	new_path.father.version = father_version;
	new_path.grandfather.version = grandfather_version;

	new_path.father.index = father_index;
	new_path.grandfather.index = grandfather_index;
	

	var new_path_base = instance_create_layer(
		new_path.x,
		path_height + new_path.sprite_height,
		"Inst_path",
		obj_path);
		new_path_base.world = world;
		new_path_base.height_ = height_;
		new_path_base.version = version;
		new_path_base.index = index;
		new_path_base.sprite_index = paths[new_path_base.world][3][new_path_base.version][new_path_base.index];
	
	for(var i=0; new_path_base.y <= room_height; i++){
		var new_path_sub_base = instance_create_layer(
		new_path.x,
		new_path_base.y + new_path.sprite_height,
		"Inst_path",
		obj_path);
		new_path_sub_base.world = new_path_base.world;
		new_path_sub_base.height_ = new_path_base.height_;
		new_path_sub_base.version = new_path_base.version;
		new_path_sub_base.index = new_path_base.index;
		new_path_sub_base.sprite_index = paths[new_path_base.world][3][new_path_base.version][new_path.index];
		new_path_base = new_path_sub_base;
	}
	
	if(path) {
		if(world != 2)	height_ = irandom(1);
		else			height_ = 0;
		version = irandom(array_length(paths[world][height_]) - 1);
	}
	
	if(obstacle) {
		var obstacle_height;
		switch(current_path.height_){
			case 0: obstacle_height = 48 - 4; break;
			case 1: obstacle_height = 32 - 4; break;
			default: obstacle_height = 0
		};
		
		var can_create = true;
		if(new_path.height_ = 1){
			if(new_path.index != 3){
				can_create = false;
			}
		}
		
		if(can_create){
			var box = instance_create_layer(
			current_path.x + current_path.sprite_width / 2,	//xx
			current_path.y + obstacle_height,				//yy camera_get_view_height(view_camera[0])
			"Inst_obstacle",								//layer
			obj_obstacle);
			box.world = world;
			new_path.obstacle = box;
		}
	
		obstacle = 0;
	}
	
	//Collectibles
	if(collectible && new_path.obstacle == noone) {
		var coin_height;
		var coin_position_x;
		var coin_position_y;
		switch(current_path.height_){
			case 0: coin_height = 16 break;
			case 1: coin_height = 0; break;
			default: coin_height = 0
		};
		
		switch(world){
			case 0: case 1:
				coin_position_x = new_path.x + new_path.sprite_width / 2;
				coin_position_y = new_path.y + coin_height;
			break;
			case 2:
				coin_position_x = new_path.x + new_path.sprite_width / 2;
				coin_position_y = irandom_range(camera_get_view_height(view_camera[0]) + 64, (camera_get_view_height(view_camera[0]) * 2) - 64);
			break;
		}
		
		var coin = instance_create_layer(
		coin_position_x,	//xx
		coin_position_y,								//yy camera_get_view_height(view_camera[0])
		"Inst_collectibles",								//layer
		obj_grape);
	
		collectible_created++;
	
		if(collectible_created >= collectible_limit) {
			collectible_limit = irandom_range(1, 3);
			collectible = 0;
			collectible_created = 0;
		}
	}
		
	if(enemie){
		var enemie_height, enemie_layer, create_alert = false, alert = noone;
		switch(new_path.world){
			case 0: case 1:
				enemie_height = choose(32, 16);
				enemie_layer = "Inst_obstacle";
				create_alert = true;
			break;
			case 2:
				enemie_height = irandom_range(-camera_get_view_height(view_camera[0]), 0);
				enemie_layer = "Inst_obstacle2";
			break;
			default:		enemie_height = 0
		};
		
		if(create_alert){
			var alert = instance_create_layer(
			camera_get_view_width(view_camera[0]) - 20,	//xx
			current_path.y + enemie_height,					//yy camera_get_view_height(view_camera[0])
			"Inst_hud",										//layer
			obj_alert);
		}
		
		var pidgeon = instance_create_layer(
		current_path.x + 200,	//xx
		current_path.y + enemie_height,					//yy camera_get_view_height(view_camera[0])
		enemie_layer,								//layer
		obj_enemie);
		pidgeon.world = world;
		pidgeon.alert = alert;
	
		enemie = 0;
	}
	delay++;
	if(delay >= (10 * global.level) / 2) {
		if(path_change == 1){
			path = 1;
			path_change = 0;
		}else {
			path = 0;
			path_change = irandom(10);
		}

		if(obstacle_create == 1){
			obstacle = 1;
			obstacle_create = 0;
		}else {
			obstacle = 0;
			obstacle_create = irandom(10);
		}
	
		if(enemie_create == 1){
			enemie = 1;
			enemie_create = 0;
		}else {
			enemie_create = irandom(40);
		}
	}

	if(collectible_create == 1){
		collectible = 1;
		collectible_create = 0;
	}else {
		collectible_create = irandom(30);
	}

}