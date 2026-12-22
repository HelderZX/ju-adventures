ja_init();
if (global.test != "") ja_test_start();
else if (os_type == os_windows && !global.browser) window_set_size(1280, 720);
