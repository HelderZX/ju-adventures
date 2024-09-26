randomize();

paths = [
	[ // WORLDS
		[ // HEIGHTS
			// VERSION [INDEX]
			[spr_desert_simple_1x1, spr_desert_simple_1x2, spr_desert_simple_1x3, spr_desert_simple_1x4, spr_desert_simple_1x5, spr_desert_simple_1x6],
			[spr_desert_detaild_1x1, spr_desert_detaild_1x2, spr_desert_detaild_1x3, spr_desert_detaild_1x4, spr_desert_detaild_1x5, spr_desert_detaild_1x6]
		],
		[
			[spr_desert_simple_2x1, spr_desert_simple_2x2, spr_desert_simple_2x3, spr_desert_simple_2x4, spr_desert_simple_2x5, spr_desert_simple_2x6],
			[spr_desert_detaild_2x1, spr_desert_detaild_2x2, spr_desert_detaild_2x3, spr_desert_detaild_2x4, spr_desert_detaild_2x5, spr_desert_detaild_2x6]
		],
		[
			[spr_desert_simple_3x1, spr_desert_simple_3x2, spr_desert_simple_3x3, spr_desert_simple_3x4, spr_desert_simple_3x5, spr_desert_simple_3x6],
			[spr_desert_detaild_3x1, spr_desert_detaild_3x2, spr_desert_detaild_3x3, spr_desert_detaild_3x4, spr_desert_detaild_3x5, spr_desert_detaild_3x6]
		],
		[
			[spr_desert_simple_4x1, spr_desert_simple_4x2, spr_desert_simple_4x3, spr_desert_simple_4x4, spr_desert_simple_4x5, spr_desert_simple_4x6],
			[spr_desert_detaild_4x1, spr_desert_detaild_4x2, spr_desert_detaild_4x3, spr_desert_detaild_4x4, spr_desert_detaild_4x5, spr_desert_detaild_4x6]
		]
	],
	[
		[
			[spr_florest_simple_1x1, spr_florest_simple_1x2, spr_florest_simple_1x3, spr_florest_simple_1x4, spr_florest_simple_1x5, spr_florest_simple_1x6],
			[spr_florest_detaild_1x1, spr_florest_detaild_1x2, spr_florest_detaild_1x3, spr_florest_detaild_1x4, spr_florest_detaild_1x5, spr_florest_detaild_1x6]
		],
		[
			[spr_florest_simple_2x1, spr_florest_simple_2x2, spr_florest_simple_2x3, spr_florest_simple_2x4, spr_florest_simple_2x5, spr_florest_simple_2x6],
			[spr_florest_detaild_2x1, spr_florest_detaild_2x2, spr_florest_detaild_2x3, spr_florest_detaild_2x4, spr_florest_detaild_2x5, spr_florest_detaild_2x6]
		],
		[
			[spr_florest_simple_3x1, spr_florest_simple_3x2, spr_florest_simple_3x3, spr_florest_simple_3x4, spr_florest_simple_3x5, spr_florest_simple_3x6],
			[spr_florest_detaild_3x1, spr_florest_detaild_3x2, spr_florest_detaild_3x3, spr_florest_detaild_3x4, spr_florest_detaild_3x5, spr_florest_detaild_3x6]
		],
		[
			[spr_florest_simple_4x1, spr_florest_simple_4x2, spr_florest_simple_4x3, spr_florest_simple_4x4, spr_florest_simple_4x5, spr_florest_simple_4x6],
			[spr_florest_detaild_4x1, spr_florest_detaild_4x2, spr_florest_detaild_4x3, spr_florest_detaild_4x4, spr_florest_detaild_4x5, spr_florest_detaild_4x6]
		]
	],
	[
		[
			[spr_ocean_simple_1x1, spr_ocean_simple_1x2, spr_ocean_simple_1x3, spr_ocean_simple_1x4, spr_ocean_simple_1x5, spr_ocean_simple_1x6]
		],
		[
			[spr_ocean_simple_1x1, spr_ocean_simple_1x2, spr_ocean_simple_1x3, spr_ocean_simple_1x4, spr_ocean_simple_1x5, spr_ocean_simple_1x6]
		],
		[
			[spr_ocean_simple_1x1, spr_ocean_simple_1x2, spr_ocean_simple_1x3, spr_ocean_simple_1x4, spr_ocean_simple_1x5, spr_ocean_simple_1x6]
		],
		[
			[spr_ocean_simple_1x1, spr_ocean_simple_1x2, spr_ocean_simple_1x3, spr_ocean_simple_1x4, spr_ocean_simple_1x5, spr_ocean_simple_1x6]
		]
	]
];

// | desert = 0 | florest = 1 | ocean = 2 |
world = 0;
// | top = 0 | mid = 1 | bottom = 2 | underground = 3 |
height_ = 0;
// | simple = 0 | detaild = 1
version = 0;
// | index = 0 <> 5 |
index = 3;

path_timer = 0;

path = 0;
path_change = 0;

collectible = 0;
collectible_create = 0;
collectible_created = 0;
collectible_limit = irandom_range(1, 4);

obstacle = 0;
obstacle_create = irandom(10);

enemie = 0;
enemie_create = irandom(40);

clamp(index, 0, array_length(paths[world][height_][version]));

void = noone;

current_path = inst_2ADE4CE3;

test = noone;

// | earth = 0 | ocean = 1 |
camera_position = 0;

world_order = [0, 2, 1, 2];

delay = 0;