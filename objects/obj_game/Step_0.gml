if (window_get_width() != global.win_w || window_get_height() != global.win_h) ja_resize();
if (global.test == "") {
	if (global.frame == 2 && os_type == os_windows) window_center();
	ja_input();
	ja_step();
	ja_music();
} else {
	// Nos testes dá vários passos por imagem, para acabar depressa
	try {
		if (global.t_warm > 0) global.t_warm--;
		else repeat (25) {
			if (global.t_done) break;
			ja_test_step();
			if (!global.t_done) ja_step();
		}
	} catch (problem) {
		ja_test_fail(problem);
	}
}
