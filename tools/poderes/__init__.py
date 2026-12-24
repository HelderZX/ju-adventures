"""Os desenhos dos poderes: nome -> (largura, altura, quadros). Cada ficheiro desta pasta desenha as suas peças."""
from importlib import import_module

PECAS = {
    'pombos': {
        'flock': (32, 32, 8),          # pombo amigo, virado para a direita, a bater asas com a camisola nas patas
        'flock_turn': (32, 32, 6),     # pombo inimigo que dá meia-volta e se junta (de virado à esquerda a virado à direita)
        'flock_free': (32, 32, 8),     # o mesmo pombo sem carga: patas recolhidas, a voar solto
        'player_fly': (40, 44, 8),     # a Julia pendurada pela camisola
        'feather': (9, 9, 6),          # pena a cair
    },
    'espetada': {
        'mount': (104, 60, 8),         # espadarte amigo sozinho, virado para a direita, a nadar
        'ride': (104, 60, 8),          # o mesmo com a Julia montada
        'ride_stab': (104, 60, 5),     # a estocada quando enfia um peixe
        'ride_mount': (104, 60, 4),    # a Julia a montar: agarra a barbatana, puxa as pernas, senta-se
        'skewer_fish1': (24, 20, 2),   # peixinhos tontos, já enfiados no bico (o centro do quadro é o furo)
        'skewer_fish2': (24, 20, 2),
        'skewer_fish3': (24, 20, 2),
        'skewer_fish4': (24, 20, 2),
    },
    'parreira': {
        'vine_stem': (16, 12, 8),      # troço de caule que se repete em fila: 4 vivos e os mesmos 4 secos
        'vine_leaf': (22, 22, 24),     # 3 folhas x 8 fases (rebento ... folha aberta, amarelada, enrolada)
        'vine_grapes': (18, 22, 7),    # cacho a crescer
        'vine_tip': (40, 40, 10),      # a ponta que avança, com gavinha a desenrolar
        'vine_dive': (40, 40, 6),      # no fim, a ponta mergulha na terra; o último quadro fica
        'vine_root': (48, 32, 6),      # o chão a abrir quando a parreira nasce
        'vine_chunk': (22, 18, 8),     # troço seco: 0-3 a cair e a rodar, 4-7 a bater no chão e a desfazer-se
        'vine_fall': (14, 14, 6),      # folha seca a cair depois de a Julia passar
    },
    'interface': {
        'touch_pidgeon': (56, 56, 2),  # botões de toque, solto e carregado, irmãos de touch_bubble
        'touch_skewer': (56, 56, 2),
        'touch_vine': (56, 56, 2),
        'scoreboard_more': (112, 59, 13),       # segunda volta da barra (11 a 20 uvas), por cima de scoreboard_bar cheia
        'scoreboard_more_full': (112, 59, 13),  # a segunda volta completa, a brilhar
        'power_burst': (80, 80, 8),    # sumo de uva a rebentar à volta da Julia quando usa um poder
    },
}


def desenhos():
    out = {}
    for ficheiro in PECAS:
        out.update(import_module('poderes.' + ficheiro).desenhos())
    return out
