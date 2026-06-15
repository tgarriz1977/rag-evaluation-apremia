from eval.calibracion import dedup_arts
from eval.calibracion import piso, gap, znorm, ESTRATEGIAS, PARAMS


def _hit(art, score, pos=False, der=False):
    return {"articulo": art, "score": score, "es_positivo": pos, "derogado": der}


def test_dedup_colapsa_al_mejor_score_y_ordena_desc():
    hits = [_hit("160", 0.515), _hit("161", 0.539, pos=True),
            _hit("160", 0.511), _hit("161", 0.508, pos=True)]
    arts, n_dup = dedup_arts(hits)
    assert [a["articulo"] for a in arts] == ["161", "160"]        # ordenado por score desc
    assert arts[0]["score"] == 0.539 and arts[1]["score"] == 0.515  # mejor score por artículo
    assert arts[0]["es_positivo"] is True                          # preserva label del mejor
    assert n_dup == 2                                              # 4 hits -> 2 artículos


def test_dedup_ignora_hits_sin_articulo():
    arts, n_dup = dedup_arts([_hit(None, 0.5), _hit("157", 0.5, pos=True)])
    assert [a["articulo"] for a in arts] == ["157"] and n_dup == 0


ARTS = [  # ordenados desc, como salen de dedup_arts
    {"articulo": "158", "score": 0.576, "es_positivo": False, "derogado": False},
    {"articulo": "161", "score": 0.539, "es_positivo": False, "derogado": False},
    {"articulo": "157", "score": 0.519, "es_positivo": True, "derogado": False},
]


def test_piso_retiene_ge_tau_y_abstiene():
    assert [a["articulo"] for a in piso(ARTS, 0.52)] == ["158", "161"]
    assert piso(ARTS, 0.60) == []                     # nada >= 0.60 -> abstención


def test_gap_abstiene_si_top1_top2_menor_margen():
    assert gap(ARTS, 0.05) == []                      # 0.576-0.539=0.037 < 0.05 -> abstiene la query
    ret = gap(ARTS, 0.03)                              # 0.037 >= 0.03 -> retiene >= top1-0.03=0.546
    assert [a["articulo"] for a in ret] == ["158"]
    assert gap(ARTS, 0.0) == ARTS                      # margen=0 = sin-filtro (ancla)


def test_gap_un_solo_articulo_pasa():
    uno = [ARTS[0]]
    assert gap(uno, 0.05) == uno                       # top2=-inf -> gap=inf >= margen -> retiene


def test_znorm_baseline_devuelve_todo_y_filtra_por_z():
    assert znorm(ARTS, float("-inf")) == ARTS          # sin-filtro
    ret = znorm(ARTS, 1.0)                              # solo el standout (158) supera z=1
    assert [a["articulo"] for a in ret] == ["158"]


def test_znorm_sigma_cero_abstiene_para_z_positivo():
    iguales = [{"articulo": x, "score": 0.5, "es_positivo": False, "derogado": False}
               for x in ("a", "b")]
    assert znorm(iguales, 0.5) == []                   # σ=0, z=0 < 0.5 -> abstención
    assert znorm(iguales, float("-inf")) == iguales    # baseline igual devuelve todo


def test_registries_existen():
    assert set(ESTRATEGIAS) == {"piso", "gap", "znorm"}
    assert set(PARAMS) == {"piso", "gap", "znorm"}
    assert PARAMS["piso"]()[0] == 0.0                  # incluye el ancla sin-filtro
    assert PARAMS["gap"]()[0] == 0.0
    assert PARAMS["znorm"]()[0] == float("-inf")


from eval.calibracion import metricas_punto, desglose_tema, piso

# 2 efectivas + 1 trampa. Efectiva A: positivo 157 + ruido 137. Efectiva B: solo positivo 96.
QUERIES = [
    {"id": "A", "tema": "presc", "es_trampa": False, "n_dup": 0, "arts": [
        {"articulo": "158", "score": 0.576, "es_positivo": False, "derogado": False},
        {"articulo": "157", "score": 0.519, "es_positivo": True, "derogado": False},
        {"articulo": "137", "score": 0.505, "es_positivo": False, "derogado": False}]},
    {"id": "B", "tema": "int", "es_trampa": False, "n_dup": 0, "arts": [
        {"articulo": "96", "score": 0.560, "es_positivo": True, "derogado": False}]},
    {"id": "T", "tema": "trampa", "es_trampa": True, "n_dup": 0, "arts": [
        {"articulo": "188", "score": 0.540, "es_positivo": False, "derogado": False}]},
]


def test_metricas_punto_recall_fuga_ruido():
    # τ=0.55: A retiene 158(0.576) → sin positivo (157=0.519<0.55) → recall pierde A;
    #         B retiene 96(0.560) positivo → recall ok; T retiene 188(0.540<0.55? no) → sin fuga
    m = metricas_punto(QUERIES, piso, 0.55)
    assert m["recall_at_10_post"] == 0.5            # 1/2 efectivas con positivo
    assert m["fuga_trampa_q"] == 0 and m["fuga_trampa_art"] == 0
    assert m["ruido_in_corpus"] == 0.5              # A retiene 158 (no-positivo) → 1 ruido / 2 efectivas


def test_metricas_punto_sin_filtro_recall_total_y_fuga_max():
    m = metricas_punto(QUERIES, piso, 0.0)
    assert m["recall_at_10_post"] == 1.0            # ambas efectivas tienen su positivo
    assert m["fuga_trampa_q"] == 1                  # la trampa retiene 188
    assert m["ruido_in_corpus"] == 1.0             # A: 158+137 no-positivos=2, B: 0 → (2+0)/2


def test_desglose_tema():
    d = desglose_tema(QUERIES, piso, 0.0)
    assert d["presc"] == 1.0 and d["int"] == 1.0    # recall por tema (solo efectivas)
    assert "trampa" not in d


from eval.calibracion import barrer, punto_operacion, caveat_gate


def test_barrer_produce_una_fila_por_param():
    filas = barrer(QUERIES, "piso")
    assert len(filas) == len(PARAMS["piso"]())
    assert filas[0]["param"] == 0.0 and "recall_at_10_post" in filas[0]


def test_punto_operacion_elige_min_fuga_con_recall_target():
    filas = [
        {"estrategia": "piso", "param": 0.50, "recall_at_10_post": 0.95, "fuga_trampa_q": 3, "fuga_trampa_art": 5, "ruido_in_corpus": 2.0},
        {"estrategia": "piso", "param": 0.55, "recall_at_10_post": 0.92, "fuga_trampa_q": 1, "fuga_trampa_art": 1, "ruido_in_corpus": 1.0},
        {"estrategia": "piso", "param": 0.60, "recall_at_10_post": 0.70, "fuga_trampa_q": 0, "fuga_trampa_art": 0, "ruido_in_corpus": 0.0},
    ]
    p = punto_operacion(filas, recall_target=0.90)
    assert p["param"] == 0.55                          # cumple recall>=0.90 con mínima fuga


def test_punto_operacion_none_si_ninguno_cumple_recall():
    filas = [{"estrategia": "piso", "param": 0.6, "recall_at_10_post": 0.5, "fuga_trampa_q": 0, "fuga_trampa_art": 0, "ruido_in_corpus": 0.0}]
    assert punto_operacion(filas, recall_target=0.90) is None


def test_caveat_gate_filtra_por_fuga_maxima():
    puntos = {
        "piso": {"param": 0.55, "recall_at_10_post": 0.92, "fuga_trampa_q": 4, "fuga_trampa_art": 6, "ruido_in_corpus": 1.0},
        "gap": {"param": 0.03, "recall_at_10_post": 0.91, "fuga_trampa_q": 1, "fuga_trampa_art": 1, "ruido_in_corpus": 0.5},
        "znorm": None,
    }
    viables = caveat_gate(puntos, fuga_max_q=2)
    assert set(viables) == {"gap"}                     # piso fuga 4>2, znorm None
