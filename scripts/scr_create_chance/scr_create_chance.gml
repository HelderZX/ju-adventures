//@param height, path, grape, pidgeon
function scr_create_chance(object){
	randomize();
	var chance = 0;
	switch(object){
		case "height":
			chance = 20;
		break;
		case "path":
			chance = 10;
		break;
		case "grape":
			chance = 25;
		break;
		case "pidgeon":
			chance = 10;
		break;
	}
	return irandom_range(0, 100) < chance;
}