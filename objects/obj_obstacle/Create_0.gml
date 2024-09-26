father = noone;
world = 0;
sprites =	[
				[spr_obstacle_desert1, spr_obstacle_desert2, spr_obstacle_desert3, spr_obstacle_desert4],
				[spr_obstacle_florest1, spr_obstacle_florest2, spr_obstacle_florest3, spr_obstacle_florest4],
				[spr_obstacle_ocean1, spr_obstacle_ocean2, spr_obstacle_ocean3, spr_obstacle_ocean4],
			];
			
sprite_array_size = array_length(sprites[world]);
index = random(sprite_array_size);