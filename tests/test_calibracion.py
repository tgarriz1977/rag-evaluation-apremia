from eval.calibracion import dedup_arts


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
