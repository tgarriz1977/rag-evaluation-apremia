import json
from pathlib import Path
import pytest

from eval.calibrar import dump_scores, cargar_queries


class FakeTarget:
    """Devuelve hits canónicos; cuenta llamadas para verificar el resume."""
    def __init__(self):
        self.llamadas = []

    async def retrieve(self, question, k=10):
        self.llamadas.append(question)
        class R:
            error = None
            retrieved_meta = [
                {"articulo": "157", "score": 0.52, "derogado": False},
                {"articulo": "157", "score": 0.49, "derogado": False},  # duplicado del mismo art
                {"articulo": "999", "score": 0.40, "derogado": False},
            ]
        return R()


@pytest.mark.asyncio
async def test_dump_escribe_filas_y_resume_saltea(tmp_path, monkeypatch):
    import eval.calibrar as C
    # escenario mínimo: 2 preguntas (1 efectiva, 1 trampa)
    class P:
        def __init__(self, id, tipo, esperados, tema):
            self.id, self.tipo, self.articulos_esperados, self.tema, self.pregunta = id, tipo, esperados, tema, id
    class Esc:
        preguntas = [P("q1", "retrieval", ["157"], "presc"), P("q2", "retrieval", [], "trampa")]
    monkeypatch.setattr(C, "cargar_escenario", lambda nombre: Esc())

    out = tmp_path / "dump.jsonl"
    t = FakeTarget()
    await dump_scores(t, out, k=10)
    filas = [json.loads(l) for l in out.read_text().splitlines() if l.strip()]
    # q1: 3 hits → 3 filas (157 dos veces + 999); q2: idem 3 → total 6
    assert len(filas) == 6
    assert {f["query_id"] for f in filas} == {"q1", "q2"}
    pos = [f for f in filas if f["query_id"] == "q1" and f["articulo"] == "157"]
    assert all(f["es_positivo"] for f in pos)                       # etiquetado correcto
    assert any(f["es_trampa"] for f in filas if f["query_id"] == "q2")
    assert len(t.llamadas) == 2

    # resume: re-correr no vuelve a llamar (ambos query_id ya dumpeados)
    await dump_scores(t, out, k=10)
    assert len(t.llamadas) == 2                                     # sin nuevas llamadas


def test_cargar_queries_dedupea_y_marca_duplicados(tmp_path):
    dump = tmp_path / "dump.jsonl"
    rows = [
        {"query_id": "q1", "tema": "presc", "es_trampa": False, "rank": 1, "articulo": "157", "score": 0.52, "derogado": False, "es_positivo": True},
        {"query_id": "q1", "tema": "presc", "es_trampa": False, "rank": 2, "articulo": "157", "score": 0.49, "derogado": False, "es_positivo": True},
        {"query_id": "q1", "tema": "presc", "es_trampa": False, "rank": 3, "articulo": "999", "score": 0.40, "derogado": False, "es_positivo": False},
    ]
    dump.write_text("\n".join(json.dumps(r) for r in rows))
    queries = cargar_queries(dump)
    assert len(queries) == 1
    q = queries[0]
    assert q["es_trampa"] is False and q["n_dup"] == 1             # 157 duplicado
    assert [a["articulo"] for a in q["arts"]] == ["157", "999"]    # dedup, mejor score, ordenado
    assert q["arts"][0]["score"] == 0.52
from eval.calibrar import analizar


def test_analizar_escribe_curvas_y_devuelve_puntos(tmp_path):
    dump = tmp_path / "dump.jsonl"
    rows = []
    # 1 efectiva con positivo claro a 0.58 + 1 trampa baja a 0.45
    rows.append({"query_id": "e1", "tema": "presc", "es_trampa": False, "rank": 1, "articulo": "157", "score": 0.58, "derogado": False, "es_positivo": True})
    rows.append({"query_id": "t1", "tema": "trampa", "es_trampa": True, "rank": 1, "articulo": "999", "score": 0.45, "derogado": False, "es_positivo": False})
    dump.write_text("\n".join(json.dumps(r) for r in rows))
    out_dir = tmp_path / "calibracion"
    res = analizar(dump, out_dir)
    assert (out_dir / "curvas.md").exists()
    texto = (out_dir / "curvas.md").read_text()
    assert "## piso" in texto and "Punto de operación" in texto
    assert set(res["puntos"]) == {"piso", "gap", "znorm"}
import subprocess, sys


def test_cli_help_lista_flags():
    out = subprocess.run([sys.executable, "-m", "eval.calibrar", "--help"],
                         cwd="/home/llaza/ARBA/Rag/rag-evaluation",
                         capture_output=True, text=True)
    assert out.returncode == 0
    assert "--base-url" in out.stdout and "--dump-only" in out.stdout and "--analyze-only" in out.stdout
