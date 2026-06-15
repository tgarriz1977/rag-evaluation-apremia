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
