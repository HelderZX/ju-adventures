alert = noone;

sprites =	[
				[spr_pidgeon],
				[spr_pidgeon],
				[spr_fish1, spr_fish2, spr_fish3, spr_fish4]
			];

world = 0;
sprite_array_size = array_length(sprites[world]) - 1;
index = irandom(sprite_array_size);