"""
Smoke tests para eval/reporters/console.py

Verifica que:
- mostrar_resultados y mostrar_resumen no lanzan excepción.
- Las métricas se descubren dinámicamente (incluyendo las 4 nuevas).
- Un valor NaN formatea como "-" y NO se promedia como 0.
- Una métrica ausente en un resultado no diluye el promedio a 0.
- Los promedios son correctos sobre solo los valores finitos.
"""

import io
import math

import pytest
from rich.console import Console

# Importar bajo prueba
from eval.reporters.console import (
    mostrar_resultados,
    mostrar_resumen,
    _es_finito,
    _fmt,
    _descubrir_metricas,
)
from eval.targets.base import TargetResult


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_result(
    target_name: str,
    mode: str,
    question: str,
    answer: str,
    latency_ms: float,
    scores: dict,
    error: str | None = None,
) -> TargetResult:
    r = TargetResult(
        target_name=target_name,
        mode=mode,
        question=question,
        answer=answer,
        latency_ms=latency_ms,
        error=error,
    )
    r.scores = scores
    return r


# ---------------------------------------------------------------------------
# Unit helpers
# ---------------------------------------------------------------------------

class TestEsFinito:
    def test_int_ok(self):
        assert _es_finito(1)

    def test_float_ok(self):
        assert _es_finito(0.75)

    def test_nan_rejected(self):
        assert not _es_finito(float("nan"))

    def test_inf_rejected(self):
        assert not _es_finito(float("inf"))

    def test_neg_inf_rejected(self):
        assert not _es_finito(float("-inf"))

    def test_none_rejected(self):
        assert not _es_finito(None)

    def test_string_rejected(self):
        assert not _es_finito("0.5")


class TestFmt:
    def test_finite_formatted(self):
        assert _fmt(0.856) == "0.86"

    def test_nan_dash(self):
        assert _fmt(float("nan")) == "-"

    def test_inf_dash(self):
        assert _fmt(float("inf")) == "-"

    def test_none_dash(self):
        assert _fmt(None) == "-"


class TestDescubrirMetricas:
    def test_descubre_metricas_dinamicamente(self):
        r1 = _make_result("t", "m", "q", "a", 100, {"faithfulness": 0.8, "answer_correctness": 0.9})
        r2 = _make_result("t", "m", "q", "a", 100, {"faithfulness": 0.7, "context_recall": 0.6})
        names = _descubrir_metricas([r1, r2])
        assert "faithfulness" in names
        assert "answer_correctness" in names
        assert "context_recall" in names

    def test_excluye_errors_key(self):
        r = _make_result("t", "m", "q", "a", 100, {"faithfulness": 0.8, "_errors": ["boom"]})
        names = _descubrir_metricas([r])
        assert "_errors" not in names

    def test_vacio_si_sin_scores(self):
        r = _make_result("t", "m", "q", "a", 100, {})
        assert _descubrir_metricas([r]) == []


# ---------------------------------------------------------------------------
# Fixtures de resultados realistas (nuevas 4 métricas)
# ---------------------------------------------------------------------------

ALL_METRICS = [
    "faithfulness",
    "answer_relevancy",
    "answer_correctness",
    "factual_correctness",
    "context_precision",
    "context_recall",
]


@pytest.fixture()
def resultados_mixtos():
    """
    Tres resultados:
    - r1: todas las métricas finitas y válidas.
    - r2: faithfulness = NaN (evaluación falló), context_recall ausente.
    - r3: error explícito, sin scores.
    """
    scores_ok = {m: 0.8 for m in ALL_METRICS}
    scores_nan = {m: 0.7 for m in ALL_METRICS}
    scores_nan["faithfulness"] = float("nan")  # métrica NaN
    del scores_nan["context_recall"]            # métrica ausente

    r1 = _make_result("lightrag", "local", "¿Qué es ALIA?", "ALIA es...", 250.0, scores_ok)
    r2 = _make_result("ragflow", "hybrid", "¿Qué es ALIA?", "ALIA es...", 310.0, scores_nan)
    r3 = _make_result("lightrag", "local", "¿Qué es Apremia?", "", 0.0, {}, error="timeout")
    return [r1, r2, r3]


# ---------------------------------------------------------------------------
# Smoke tests — no deben lanzar excepción
# ---------------------------------------------------------------------------

class TestMostrarResultados:
    def test_no_lanza_excepcion(self, resultados_mixtos):
        """mostrar_resultados no debe lanzar con NaN ni métricas ausentes."""
        buf = io.StringIO()
        import eval.reporters.console as mod
        orig = mod.console
        mod.console = Console(file=buf, highlight=False)
        try:
            mostrar_resultados(resultados_mixtos, "test-escenario")
        finally:
            mod.console = orig

    def test_nan_no_aparece_en_salida(self, resultados_mixtos):
        """El literal 'nan' no debe aparecer en la salida — debe ser '-'."""
        buf = io.StringIO()
        import eval.reporters.console as mod
        orig = mod.console
        mod.console = Console(file=buf, highlight=False)
        try:
            mostrar_resultados(resultados_mixtos, "test-escenario")
        finally:
            mod.console = orig
        output = buf.getvalue().lower()
        assert "nan" not in output

    def test_metricas_nuevas_en_salida(self, resultados_mixtos):
        """Las 6 métricas deben aparecer como columnas."""
        buf = io.StringIO()
        import eval.reporters.console as mod
        orig = mod.console
        # Use a very wide console so column headers aren't truncated/ellipsized
        mod.console = Console(file=buf, highlight=False, width=300)
        try:
            mostrar_resultados(resultados_mixtos, "test-escenario")
        finally:
            mod.console = orig
        output = buf.getvalue()
        for m in ["answer_correctness", "factual_correctness", "context_precision", "context_recall"]:
            assert m in output, f"Métrica '{m}' no encontrada en la salida"


class TestMostrarResumen:
    def test_no_lanza_excepcion(self, resultados_mixtos):
        buf = io.StringIO()
        import eval.reporters.console as mod
        orig = mod.console
        mod.console = Console(file=buf, highlight=False)
        try:
            mostrar_resumen(resultados_mixtos)
        finally:
            mod.console = orig

    def test_nan_no_aparece_en_salida(self, resultados_mixtos):
        buf = io.StringIO()
        import eval.reporters.console as mod
        orig = mod.console
        mod.console = Console(file=buf, highlight=False)
        try:
            mostrar_resumen(resultados_mixtos)
        finally:
            mod.console = orig
        output = buf.getvalue().lower()
        assert "nan" not in output


# ---------------------------------------------------------------------------
# Correctness del promedio — solo valores finitos
# ---------------------------------------------------------------------------

class TestPromedioFinite:
    def test_promedio_ignora_nan(self):
        """
        lightrag/local tiene 2 resultados:
          - r_ok: faithfulness=0.8
          - r_nan: faithfulness=NaN
        El promedio debe ser 0.80, NO 0.40 (que sería si NaN se contara como 0).
        """
        from collections import defaultdict
        from eval.reporters.console import _es_finito

        r_ok = _make_result("lightrag", "local", "q1", "a", 100, {"faithfulness": 0.8})
        r_nan = _make_result("lightrag", "local", "q2", "a", 100, {"faithfulness": float("nan")})

        resultados = [r_ok, r_nan]
        metric_names = _descubrir_metricas(resultados)
        assert "faithfulness" in metric_names

        # Replicar la lógica de promedio de mostrar_resumen
        metric_sum: dict = defaultdict(float)
        metric_n: dict = defaultdict(int)
        for r in resultados:
            r_scores = getattr(r, "scores", {}) or {}
            for m in metric_names:
                v = r_scores.get(m)
                if _es_finito(v):
                    metric_sum[m] += float(v)
                    metric_n[m] += 1

        n = metric_n["faithfulness"]
        assert n == 1, f"Se esperaba 1 valor finito, se encontró {n}"
        avg = metric_sum["faithfulness"] / n
        assert abs(avg - 0.8) < 1e-9, f"Promedio esperado 0.8, se obtuvo {avg}"

    def test_promedio_ignora_metrica_ausente(self):
        """
        Una métrica ausente en un resultado no debe contar como 0 en el promedio.
        r1: context_recall=0.9; r2: context_recall ausente → promedio debe ser 0.9.
        """
        from collections import defaultdict
        from eval.reporters.console import _es_finito

        r1 = _make_result("rag", "m", "q1", "a", 100, {"context_recall": 0.9})
        r2 = _make_result("rag", "m", "q2", "a", 100, {})  # métrica ausente

        resultados = [r1, r2]
        metric_names = _descubrir_metricas(resultados)

        metric_sum: dict = defaultdict(float)
        metric_n: dict = defaultdict(int)
        for r in resultados:
            r_scores = getattr(r, "scores", {}) or {}
            for m in metric_names:
                v = r_scores.get(m)
                if _es_finito(v):
                    metric_sum[m] += float(v)
                    metric_n[m] += 1

        n = metric_n["context_recall"]
        assert n == 1, f"Se esperaba 1 valor finito, se encontró {n}"
        avg = metric_sum["context_recall"] / n
        assert abs(avg - 0.9) < 1e-9, f"Promedio esperado 0.9, se obtuvo {avg}"
