if (ja_screen_w() != global.win_w || ja_screen_h() != global.win_h) ja_resize();
if (global.browser && !global.shown) { global.shown = true; ja_browser_started(); }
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
			if (global.t_hold > 0) { global.t_hold--; break; }
			ja_test_step();
			if (global.t_hold > 0) break; // parou para a fotografia; o passo acaba depois
			if (!global.t_done) ja_step();
		}
	} catch (problem) {
		ja_test_fail(problem);
	}
}
