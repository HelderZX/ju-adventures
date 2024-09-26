// Script assets have changed for v2.3.0 see
// https://help.yoyogames.com/hc/en-us/articles/360005277377 for more information
function scr_parallax(theme){
	layer_hspeed(layer_get_id("Backgrounds"), -global.vel/1.8);
	layer_hspeed(layer_get_id("Backgrounds2"), -global.vel/2);
	layer_hspeed(layer_get_id("BackgroundsBack"), -global.vel/3);
	layer_hspeed(layer_get_id("BackgroundsCover"), -global.vel/3.5);
	if(theme == "ocean"){
		layer_hspeed(layer_get_id("BackgroundsOcean"), -global.vel/1.5);
		layer_hspeed(layer_get_id("BackgroundsOcean2"), -global.vel/2);
		layer_hspeed(layer_get_id("BackgroundsOceanBubbles"), -global.vel);
		layer_vspeed(layer_get_id("BackgroundsOceanBubbles"), -global.vel/6);
	}	
}