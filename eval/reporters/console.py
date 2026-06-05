"""
Console reporter — muestra resultados en tabla formateada.

Data-driven: las columnas de métricas se descubren de r.scores (sin hardcodear).
Finite-safe: NaN / ausente → "-"; promedios solo sobre valores finitos.
"""

import math

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from ..targets.base import TargetResult


console = Console()


def _es_finito(v) -> bool:
    """True si v es un número real finito (descarta None, NaN, inf)."""
    return isinstance(v, (int, float)) and math.isfinite(v)


def _fmt(v) -> str:
    """Formatea un score: número finito → '0.00', cualquier otra cosa → '-'."""
    return f"{v:.2f}" if _es_finito(v) else "-"


def _descubrir_metricas(resultados: list) -> list[str]:
    """Retorna la lista ordenada de métricas presentes en cualquier resultado (excluye _errors)."""
    names: set[str] = set()
    for r in resultados:
        for k in (getattr(r, "scores", {}) or {}):
            if k != "_errors":
                names.add(k)
    return sorted(names)


def mostrar_resultados(
    resultados: list[TargetResult],
    escenario: str,
    scores: dict | None = None,
):
    """Muestra una tabla comparativa de resultados."""
    console.print()
    console.print(Panel(f"[bold blue]Resultados - {escenario}[/]", box=box.ROUNDED))
    console.print()

    metric_names = _descubrir_metricas(resultados)

    # Agrupar por pregunta
    preguntas: dict[str, list] = {}
    for r in resultados:
        key = r.question[:60]
        if key not in preguntas:
            preguntas[key] = []
        preguntas[key].append(r)

    for pregunta_corta, items in preguntas.items():
        table = Table(
            title=f"[yellow]{pregunta_corta}[/]",
            box=box.SIMPLE,
            show_lines=True,
        )
        table.add_column("Target", style="cyan", no_wrap=True)
        table.add_column("Modo", style="magenta")
        table.add_column("Latencia", justify="right")
        for m in metric_names:
            table.add_column(m, justify="right", style="bold yellow")
        table.add_column("Respuesta (primeros 120 chars)", style="green")

        for r in items:
            status = r.error or r.answer[:120].replace("\n", " ")
            latencia = f"{r.latency_ms:.0f}ms"
            r_scores = getattr(r, "scores", {}) or {}
            row = [r.target_name, r.mode, latencia]
            for m in metric_names:
                row.append(_fmt(r_scores.get(m)))
            row.append(status)
            table.add_row(*row)

        console.print(table)
        console.print()


def mostrar_resumen(resultados: list[TargetResult]):
    """Muestra resumen estadístico por target (data-driven, finite-safe)."""
    from collections import defaultdict

    metric_names = _descubrir_metricas(resultados)

    # Acumuladores: por grupo (target_name / mode)
    # metric_sum[m] y metric_n[m] para promediar solo finitos
    def _nuevo_grupo():
        return {
            "queries": 0,
            "errores": 0,
            "latencia_total": 0.0,
            "metric_sum": defaultdict(float),
            "metric_n": defaultdict(int),
        }

    stats: dict = defaultdict(_nuevo_grupo)

    for r in resultados:
        key = f"{r.target_name} / {r.mode}"
        g = stats[key]
        g["queries"] += 1
        g["latencia_total"] += r.latency_ms or 0.0

        r_scores = getattr(r, "scores", {}) or {}
        # Cuenta como error si: r.error explícito, o alguna métrica presente es no-finita (NaN).
        nan_heavy = any(
            m in r_scores and not _es_finito(r_scores[m])
            for m in metric_names
        )
        if r.error or nan_heavy:
            g["errores"] += 1

        for m in metric_names:
            v = r_scores.get(m)
            if _es_finito(v):
                g["metric_sum"][m] += float(v)
                g["metric_n"][m] += 1

    table = Table(title="[bold]Resumen por target[/]", box=box.ROUNDED)
    table.add_column("Target / Modo")
    table.add_column("Consultas", justify="right")
    table.add_column("Errores", justify="right")
    table.add_column("Lat. promedio", justify="right")
    for m in metric_names:
        table.add_column(f"{m} prom.", justify="right", style="bold yellow")

    for key, g in sorted(stats.items()):
        avg_lat = g["latencia_total"] / max(g["queries"], 1)
        row = [key, str(g["queries"]), str(g["errores"]), f"{avg_lat:.0f}ms"]
        for m in metric_names:
            n = g["metric_n"].get(m, 0)
            row.append(f"{g['metric_sum'][m] / n:.2f}" if n > 0 else "-")
        table.add_row(*row)

    console.print(table)
    console.print()
