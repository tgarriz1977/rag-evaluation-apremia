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


import pytest, yaml, json
from pathlib import Path
from eval import sweep as sw

PREGUNTAS = """escenario: "CF test"
version: 1
preguntas:
  - {id: "cf-1", pregunta: "¿prescripción?", tipo: retrieval, articulos_esperados: ["157"]}
  - {id: "cf-t", pregunta: "¿ganancias?", tipo: retrieval, articulos_esperados: []}
"""

class FakeTarget:
    def __init__(self): self.retrieves = 0
    async def retrieve(self, q, k=5):
        self.retrieves += 1
        from eval.targets.base import TargetResult
        chunk = {"text": "### ARTÍCULO 157. x", "articulo": "157", "score": 0.9}
        return TargetResult(target_name="f", mode="retrieve", question=q, answer="",
                            latency_ms=1.0, retrieved_chunks=[chunk["text"]], retrieved_meta=[chunk])

@pytest.mark.asyncio
async def test_correr_sweep_prepara_minimo_y_checkpointea(tmp_path, monkeypatch):
    ds = tmp_path / "cf-test"; (ds / "corpus" / "por-articulo").mkdir(parents=True)
    (ds / "corpus" / "doc-unico").mkdir(parents=True)
    (ds / "corpus" / "por-articulo" / "art-0157.md").write_text("### ARTÍCULO 157. x", encoding="utf-8")
    (ds / "corpus" / "doc-unico" / "codigo-fiscal.md").write_text("### ARTÍCULO 157. x", encoding="utf-8")
    (ds / "preguntas.yaml").write_text(PREGUNTAS, encoding="utf-8")
    monkeypatch.setattr("eval.dataset.DATASETS_DIR", tmp_path)
    monkeypatch.setattr(sw, "DATASETS_DIR", tmp_path)

    llamadas = {"clear": 0, "upload": 0, "reindex": 0}
    async def fake_preparar_http(base_url, accion, **kw):
        llamadas[accion] += 1
    monkeypatch.setattr(sw, "_http_poc", fake_preparar_http)

    spec = {"escenario": "cf-test", "nombre": "t1", "ks": [1, 5],
            "dimensiones": {"corpus_variant": ["por-articulo", "doc-unico"],
                            "chunk_size": [500, 1000], "chunk_overlap": [100], "k": [5]}}
    spec_path = tmp_path / "spec.yaml"; spec_path.write_text(yaml.safe_dump(spec), encoding="utf-8")

    target = FakeTarget()
    await sw.correr_sweep(spec_path, target=target)

    assert llamadas["clear"] == 2 and llamadas["reindex"] == 4   # 2 variantes; 4 combos de chunking
    assert target.retrieves == 4 * 2                              # 4 configs × 2 preguntas
    lineas = (tmp_path / "cf-test" / "sweeps" / "t1" / "resultados.jsonl").read_text().strip().splitlines()
    assert len(lineas) == 4
    fila = json.loads(lineas[0])
    assert fila["metricas"]["recall_at_5"] == 1.0 and fila["metricas"]["trampa_max_score"] == 0.9

    target2 = FakeTarget()
    await sw.correr_sweep(spec_path, target=target2)              # resume: todo done
    assert target2.retrieves == 0
