from eval.sweep import expandir, config_id

DIMS = {"corpus_variant": ["por-articulo", "doc-unico"], "chunk_size": [500, 1000],
        "chunk_overlap": [100], "k": [5, 10]}


def test_expandir_producto_y_orden():
    cfgs = expandir(DIMS)
    assert len(cfgs) == 8
    variantes = [c["corpus_variant"] for c in cfgs]
    assert variantes == sorted(variantes)
    primero = cfgs[0]
    assert primero == {"corpus_variant": "doc-unico", "chunk_size": 500, "chunk_overlap": 100, "k": 5}
    assert cfgs[1]["k"] == 10 and cfgs[1]["chunk_size"] == 500   # solo cambia k entre 0 y 1


def test_config_id_estable_y_unico():
    cfgs = expandir(DIMS)
    ids = [config_id(c) for c in cfgs]
    assert len(set(ids)) == 8
    assert config_id(dict(reversed(list(cfgs[0].items())))) == ids[0]   # orden de keys no importa
