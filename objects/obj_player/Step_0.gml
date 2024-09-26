
//Inputs
if(state != "swim") var up = keyboard_check_pressed(vk_space) || keyboard_check_pressed(ord("W"));
else var up = keyboard_check(vk_space) || keyboard_check(ord("W"));
var down = keyboard_check_pressed(vk_down) ||  keyboard_check(ord("S"));
var against_jump = keyboard_check_pressed(vk_down) ||  keyboard_check_pressed(ord("S"));
var right = keyboard_check(vk_right) || keyboard_check(ord("D"));
var left = keyboard_check(vk_left) || keyboard_check(ord("A"));
var special = global.grapes >= obj_controller.grapes_to_power and keyboard_check_pressed(ord("E"));
var on_floor = place_meeting(x, y + 5, obj_path);
var inside = place_meeting(x, y, obj_path);
var swim = y >= 232;
var follow_void = false;

if(x <= -20 || place_meeting(x, y, obj_obstacle) || place_meeting(x, y, obj_enemie)) dead = true;

if(dead){
	scr_screenshake(20, 3, 0.3);
	instance_destroy();
}

if(instance_exists(obj_path_spawner)){
	var void = obj_path_spawner.void;
	if(void != noone){
		if(void.on_range) follow_void = true;
	}
}

var move = right - left;
hsp = move * run_speed;

switch(state){
	case "run": case "jump":
		if(against_jump) vsp = jump_speed;
		
		if(!inside) vsp += grv;

		if(up and on_floor){
			vsp = -jump_speed;
		}
	break;
	case "swim": 
		var v_move = down - up;
		vsp = v_move * swim_speed;
		vsp += (grv / 2);
		if(vsp < 0 and y + vsp < 232 + 10)	vsp = 0;
		if(y + vsp > room_height - 40)		vsp = 0;
	break;
}

if(place_meeting(x, y + vsp, obj_path)){
	while(!place_meeting(x, y + sign(vsp), obj_path)){
		y += sign(vsp);
	}
	vsp = 0;
}

var col_front = place_meeting(x + 5, y, obj_path);

if(col_front){
	hsp = -global.vel;
	if(up) vsp = -jump_speed;
}else if(x != x_start){
	x = lerp(x, x_start, .05);
}

if(follow_void) state = "void";

x += hsp;
y += vsp;

switch(state){
	case "void":
		vsp = 0;
		if(void == noone) return;
		
		y = lerp(y, void.y, global.level / 30);
		image_angle = lerp(image_angle, 0, .04)
		if(swim){
			sprite_index = spr_player_swim;
			image_speed = 1;
		}else{
			sprite_index = spr_player_jump;
			image_speed = 0;
			image_index = 3;
		}
		if(!follow_void || !void){
			state = "jump";
		}
	break;
	case "run":
		image_angle = 0;
		sprite_index = spr_player_run;
		if(vsp < 0){
			image_index = 0;
			state = "jump";
		}
		if(swim) state = "swim";
	break;
	case "jump":
		sprite_index = spr_player_jump;
		if(image_index > image_number-1){
			image_speed = 0;
		}
		if(vsp == 0 and on_floor){
			image_speed = 1;
			state = "run";
		}
		if(swim) state = "swim";
	break;
	case "swim":
		sprite_index = spr_player_swim;
		image_speed = 1;
		if(!swim) state = "jump";
		if(v_move == -1) image_angle = lerp(image_angle, 20, .04)
		else if(v_move == 1) image_angle = lerp(image_angle, -20, .04)
		else if(v_move == 0) image_angle = lerp(image_angle, 0, .04)
	break;
}

bubble = special;
if(bubble){
	if(!instance_exists(obj_bubble)){
		var my_bubble = instance_create_layer(x, y, "Inst_effects", obj_bubble);
		my_bubble.father = id;
		global.power_grapes = 0;
	}
}

