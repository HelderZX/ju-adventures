if(scr_path(global.vel)) instance_destroy();

y = anchorY + sin(timer*frequency)*amplitude;
timer++;

if(instance_exists(obj_player)){
	if(place_meeting(x, y, obj_player)){
		global.power_grapes++;
		global.grapes++;
		var anim = instance_create_layer(x, y, "Inst_collectibles", obj_animEnd);
		anim.sprite_index = spr_grapeDestroy;
		instance_destroy();
	}
}