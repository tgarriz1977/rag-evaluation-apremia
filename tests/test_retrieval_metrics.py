import math
from eval.retrieval import articulos_de_chunk, normalizar, score_pregunta

CHUNK_157 = {"text": "### ARTÍCULO 157. — LIBRO PRIMERO · TÍTULO X\n\nPrescriben por cinco (5) años...",
             "articulo": "157", "score": 0.91}
CHUNK_159 = {"text": "### ARTÍCULO 159. — ...\n\nEl término de la prescripción...", "articulo": None, "score": 0.80}
CHUNK_RUIDO = {"text": "texto sin header, cola de un artículo anterior", "articulo": None, "score": 0.70}


def test_normalizar():
    assert normalizar("184 bis") == "184-bis" and normalizar("157.") == "157" and normalizar(" 157°") == "157"


def test_normalizar_quita_tildes():
    assert normalizar("184 quinqués") == "184-quinques"


def test_articulos_de_chunk_metadata_y_header():
    assert articulos_de_chunk(CHUNK_157) == {"157"}
    assert articulos_de_chunk(CHUNK_159) == {"159"}     # sin metadata: cae al header del texto
    assert articulos_de_chunk(CHUNK_RUIDO) == set()     # sin header ni metadata: no atribuible


def test_score_pregunta_hit_en_rank_2():
    m = score_pregunta(["159"], [CHUNK_157, CHUNK_159, CHUNK_RUIDO], ks=(1, 3, 5))
    assert m["recall_at_1"] == 0.0 and m["recall_at_3"] == 1.0 and m["recall_at_5"] == 1.0
    assert m["mrr"] == 0.5                               # primer hit en rank 2
    assert m["precision_at_3"] == 1 / 3


def test_score_pregunta_multi_esperado_parcial():
    m = score_pregunta(["157", "200"], [CHUNK_157, CHUNK_RUIDO], ks=(3,))
    assert m["recall_at_3"] == 0.5                       # 1 de 2 esperados


def test_trampa_devuelve_max_score_y_sin_recall():
    m = score_pregunta([], [CHUNK_157, CHUNK_RUIDO], ks=(5,))
    assert m["trampa_max_score"] == 0.91
    assert math.isnan(m["recall_at_5"]) and math.isnan(m["mrr"])   # indefinidos, fuera de agregados
