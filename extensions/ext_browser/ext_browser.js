// O que o GameMaker não sabe perguntar ao browser.

// Toques e cliques no jogo, guardados pela ordem em que acontecem. Cada um:
// [0 pousou | 1 mexeu | 2 levantou, dedo, x, y, botão], com x e y em pixels da página
var ja_events = [];
var ja_event = null;
var ja_left = 0;

(function () {
	var fingers = [];
	function finger(id, add) {
		var at = fingers.indexOf(id);
		if (at < 0 && add) {
			at = fingers.indexOf(-1);
			if (at < 0) at = fingers.length;
			fingers[at] = id;
		}
		return at;
	}
	function note(kind, e) {
		if (kind === 0 && e.target !== document.getElementById("canvas")) return;
		var d = finger(e.pointerId, kind === 0);
		if (d < 0) return;
		if (kind === 2) fingers[d] = -1;
		ja_events.push([kind, d, e.clientX, e.clientY, e.button]);
	}
	window.addEventListener("pointerdown", function (e) { note(0, e); }, true);
	window.addEventListener("pointermove", function (e) { note(1, e); }, true);
	window.addEventListener("pointerup", function (e) { note(2, e); }, true);
	window.addEventListener("pointercancel", function (e) { note(2, e); }, true);
	// Ao sair da página nenhum dedo fica preso, e o jogo fica a saber que se saiu
	document.addEventListener("visibilitychange", function () { if (document.hidden) ja_left = 1; });
	window.addEventListener("blur", function () {
		ja_left = 1;
		for (var d = 0; d < fingers.length; d++) {
			if (fingers[d] !== -1) ja_events.push([2, d, -1, -1, 0]);
			fingers[d] = -1;
		}
	});
})();

// Passa ao toque seguinte; 0 quando já não há mais
function ja_browser_next() {
	ja_event = ja_events.length ? ja_events.shift() : null;
	return ja_event ? 1 : 0;
}

// Um dado do toque atual: 0 o que foi, 1 o dedo, 2 x, 3 y, 4 o botão do rato
function ja_browser_event(what) {
	return ja_event ? ja_event[what] : -1;
}

// 1 se a página deixou de estar à vista desde a última vez que se perguntou
function ja_browser_left() {
	var was = ja_left;
	ja_left = 0;
	return was;
}

// Quantos pixels do ecrã cabem num pixel da página: 1 num monitor comum, 2 a 3 num telemóvel
function ja_browser_ratio() {
	return window.devicePixelRatio || 1;
}

// 1 se o aparelho se usa com o dedo
function ja_browser_touch() {
	return window.matchMedia && window.matchMedia("(pointer: coarse)").matches ? 1 : 0;
}

// O jogo já corre: tira a página de espera que o cobria
function ja_browser_started() {
	var wait = document.getElementById("espera");
	if (wait) wait.parentNode.removeChild(wait);
	return 1;
}
