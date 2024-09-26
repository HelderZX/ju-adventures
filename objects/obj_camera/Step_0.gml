
if (shake) 
{ 
   shake_time -= 1; 
   var _xval = choose(-shake_magnitude, shake_magnitude); 
   var _yval = choose(-shake_magnitude, shake_magnitude); 
   camera_set_view_pos(view_camera[0], lerp(camera_get_view_x(view_camera[0]), _xval, .25),  lerp(camera_get_view_y(view_camera[0]), obj_controller.cam_height + _yval, .25)); 

   if (shake_time <= 0) 
   { 
      shake_magnitude -= shake_fade; 

      if (shake_magnitude <= 0) 
      { 
         camera_set_view_pos(view_camera[0], 0, obj_controller.cam_height); 
         shake = false; 
      } 
   } 
}