#!/usr/bin/env python3
"""
RAG Evaluation Runner — orquesta la evaluacion de PoCs.

Uso:
    python -m eval.runner <escenario>
    python -m eval.runner <escenario> --target lightrag,llamaindex  # filtrar targets
    python -m eval.runner <escenario> --dry-run                    # solo mostrar que se haria
"""

import sys

# Compatibilidad: Ragas espera imports viejos de Vertex AI que en langchain-community moderna no existen.
# Redireccionamos el modulo deprecado de community al paquete especializado.
try:
    import langchain_google_vertexai
    sys.modules['langchain_community.chat_models.vertexai'] = langchain_google_vertexai
except ImportError:
    pass

import asyncio
import argparse
import json as _json
import math
from pathlib import Path

import yaml

from .dataset import cargar_escenario, DATASETS_DIR
from .targets.generic_target import GenericTarget
from .targets.lightrag import LightRAGTarget
from .targets.ragflow import RAGFlowTarget
from .reporters.console import mostrar_resultados, mostrar_resumen
from .reporters.langfuse_reporter import LangFuseReporter
from .targets.base import TargetResult
from .metrics import score_sample
from .judges.claude_code_llm import ClaudeCodeRateLimit

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def _checkpoint_path(escenario_nombre: str) -> Path:
    return DATASETS_DIR / escenario_nombre / ".checkpoint.json"


def _load_done(path) -> set:
    from pathlib import Path as _P
    path = _P(path)
    if not path.exists():
        return set()
    try:
        return {tuple(x) for x in _json.loads(path.read_text())}
    except Exception:
        return set()


def _mark_done(path, target: str, mode: str, pid: str) -> None:
    from pathlib import Path as _P
    path = _P(path)
    done = _load_done(path)
    done.add((target, mode, pid))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_json.dumps(sorted(done)))


async def _result_rate_limit(target_name: str, mode: str, pregunta) -> TargetResult:
    """TargetResult de fallback cuando `query` no llegó a devolver por rate-limit."""
    r = TargetResult(
        target_name=target_name,
        mode=mode,
        question=pregunta.pregunta,
        answer="",
        latency_ms=0.0,
        error="rate-limit",
    )
    r.scores = {}
    return r


def cargar_config():
    """Carga config.yaml con validacion basica."""
    path = CONFIG_PATH
    if not path.exists():
        print(f"[ERROR] No se encuentra {path}")
        print("Copiá config.yaml desde el template y completá las credenciales.")
        sys.exit(1)

    with open(path) as f:
        cfg = yaml.safe_load(f)

    # Validar LangFuse
    lf = cfg.get("langfuse", {})
    if not lf.get("public_key") or not lf.get("secret_key"):
        print("[WARN] LangFuse credenciales vacias — los resultados no se guardaran en LangFuse")
        cfg["langfuse_ok"] = False
    else:
        cfg["langfuse_ok"] = True

    return cfg


def crear_targets(cfg: dict, filtro: list[str] | None = None) -> list:
    """Crea los objetos Target segun config, opcionalmente filtrados."""
    targets_cfg = cfg.get("targets", {})
    targets = []

    for key, tcfg in targets_cfg.items():
        if filtro and key not in filtro:
            continue

        if key == "lightrag":
            t = LightRAGTarget(
                base_url=tcfg["base_url"],
                modes=tcfg["modes"],
            )
        elif key == "ragflow":
            t = RAGFlowTarget(
                base_url=tcfg["base_url"],
                modes=tcfg["modes"],
                api_key=tcfg.get("api_key", ""),
            )
        else:
            t = GenericTarget(
                name=tcfg["name"],
                base_url=tcfg["base_url"],
                modes=tcfg["modes"],
                ingest_endpoint=tcfg.get("ingest_endpoint", "/ingest"),
                reindex_endpoint=tcfg.get("reindex_endpoint"),
                query_endpoint=tcfg.get("query_endpoint", "/query"),
                retrieve_endpoint=tcfg.get("retrieve_endpoint", "/retrieve"),
            )
        targets.append(t)

    return targets


async def ejecutar_escenario(
    escenario_nombre: str,
    targets: list,
    langfuse: LangFuseReporter | None,
    cfg: dict,
    timestamp: str,
    dry_run: bool = False,
    skip_upload: bool = False,
    skip_reindex: bool = False,
):
    """Runner principal."""

    # 1. Cargar escenario
    print(f"\n{'='*60}")
    print(f"  Cargando escenario: {escenario_nombre}")
    print(f"{'='*60}")
    escenario = cargar_escenario(escenario_nombre)

    if dry_run:
        print(f"\n[Dry-run] Mostrando lo que se ejecutaria:")
        print(f"  Documentos a subir: {list(escenario.docs_dir.glob('*'))}")
        print(f"  Preguntas: {len(escenario.preguntas)}")
        print(f"  Targets:")
        for t in targets:
            print(f"    - {t.name} ({t.base_url}) modos: {', '.join(t.modes)}")
        print(f"  Total consultas: {len(escenario.preguntas) * sum(len(t.modes) for t in targets)}")
        return

    # 2. Subir documentos a cada target
    if not skip_upload:
        print(f"\n{'─'*60}")
        print(f"  Subiendo documentos...")
        documentos = list(escenario.docs_dir.glob("*"))
        for t in targets:
            print(f"\n  [{t.name}] Subiendo {len(documentos)} archivos...")
            for doc in documentos:
                ok = await t.upload_document(doc)
                status = "OK" if ok else "FAIL"
                print(f"    {status}: {doc.name}")
                # Dejar respirar al parser (evita sobrecargar Docling con 503)
                if t.name in ("MS GraphRAG", "LightRAG", "RAGFlow"):
                    await asyncio.sleep(2)
    else:
        print(f"\n[INFO] Saltando subida de documentos por pedido del usuario.")

    # 3. Reindex
    if not skip_reindex:
        print(f"\n{'─'*60}")
        print(f"  Reindexando...")
        for t in targets:
            ok = await t.reindex()
            status = "OK" if ok else "FAIL"
            print(f"  [{t.name}] reindex: {status}")
            
            # Si es MS GraphRAG, pausamos el script para que el usuario corra el Job en el cluster
            if t.name == "MS GraphRAG":
                print(f"\n[!] ATENCIÓN: MS GraphRAG requiere indexación manual en el cluster.")
                print(f"    Por favor, abrí otra terminal y ejecutá el Job de Kubernetes:")
                print(f"    kubectl -n graphrag-ms delete job graphrag-ms-index 2>/dev/null")
                print(f"    kubectl -n graphrag-ms create job --from=cronjob/graphrag-ms-index manual-index")
                print(f"    ")
                print(f"    Monitoreá el progreso y, una vez que el Job finalice con éxito:")
                input("    ▶ Presioná ENTER en esta terminal para continuar con las preguntas de evaluación...")
    else:
        print(f"\n[INFO] Saltando reindexacion por pedido del usuario.")

    # 4. Correr preguntas
    print(f"\n{'─'*60}")
    print(f"  Ejecutando preguntas...")
    resultados = []
    total = len(escenario.preguntas) * sum(len(t.modes) for t in targets)
    done_n = 0

    # Mapeo pregunta.id -> tipo (para segmentar el reporte).
    preguntas_by_id = {p.id: p.tipo for p in escenario.preguntas}
    metric_names = cfg.get("eval", {}).get("metrics", [])

    # Checkpoint/resume: salta (target, mode, pregunta.id) ya procesados.
    cp = _checkpoint_path(escenario_nombre)
    done = _load_done(cp)

    for t in targets:
        for mode in t.modes:
            for pregunta in escenario.preguntas:
                done_n += 1
                key = (t.name, mode, pregunta.id)
                if key in done:
                    print(f"  [{done_n}/{total}] SKIP (checkpoint) {t.name}/{mode}: {pregunta.id}")
                    continue

                print(f"  [{done_n}/{total}] {t.name}/{mode}: {pregunta.pregunta[:50]}...")

                # query + score con reintentos por rate-limit (best-effort).
                result = None
                MAX_ATTEMPTS = 4
                for attempt in range(MAX_ATTEMPTS):
                    try:
                        result = await t.query(pregunta.pregunta, mode)
                        # Etiquetar el resultado con id/tipo para el reporte.
                        result.pregunta_id = pregunta.id
                        result.tipo = pregunta.tipo

                        # 4.1 Enviar trace a LangFuse si está activo.
                        trace_id = None
                        if langfuse:
                            try:
                                trace_id = langfuse.create_trace(result, escenario.nombre)
                            except Exception as lf_err:
                                print(f"    [WARN] No se pudo registrar trace en LangFuse: {lf_err}")

                        # 4.2 Evaluar con RAGAS (reference + retrieved_contexts).
                        scores = await score_sample(
                            pregunta=pregunta.pregunta,
                            respuesta=result.answer,
                            reference=getattr(pregunta, "respuesta_esperada", None),
                            retrieved_contexts=result.retrieved_chunks,
                            names=metric_names,
                            cfg=cfg,
                        )
                        result.scores = scores
                        if langfuse and trace_id:
                            for mname, mval in scores.items():
                                if mname == "_errors" or not isinstance(mval, (int, float)) or (isinstance(mval, float) and math.isnan(mval)):
                                    continue
                                try:
                                    langfuse.client.create_score(trace_id=trace_id, name=mname, value=float(mval))
                                except Exception as lf_err:
                                    print(f"    [WARN] score LangFuse: {lf_err}")
                        break
                    except ClaudeCodeRateLimit as rl_err:
                        if attempt < MAX_ATTEMPTS - 1:
                            espera = 10 * 2 ** attempt
                            print(f"    [WARN] rate-limit (intento {attempt + 1}/{MAX_ATTEMPTS}); esperando {espera}s: {rl_err}")
                            await asyncio.sleep(espera)
                            continue
                        # Último intento: registrar el sample como error y seguir (no abortar la corrida).
                        print(f"    [ERROR] rate-limit persistente tras {MAX_ATTEMPTS} intentos; se omite el sample.")
                        if result is None:
                            result = await _result_rate_limit(t.name, mode, pregunta)
                        else:
                            result.error = "rate-limit"
                            result.scores = {}
                        result.pregunta_id = pregunta.id
                        result.tipo = pregunta.tipo
                        break

                resultados.append(result)

                # Checkpoint: marcar el sample como procesado.
                _mark_done(cp, *key)
                done.add(key)

    # 5. Mostrar resultados
    print(f"\n{'='*60}")
    print(f"  RESULTADOS")
    print(f"{'='*60}")
    mostrar_resultados(resultados, escenario.nombre)
    mostrar_resumen(resultados)
    
    # 5.5 Guardar informe local de resultados
    try:
        guardar_informe_local(resultados, escenario_nombre, timestamp, preguntas_by_id)
    except Exception as e:
        print(f"    [ERROR] No se pudo guardar el informe local: {e}")

    # 6. Flush LangFuse
    if langfuse:
        print("\n  Enviando datos a LangFuse...")
        langfuse.flush()
        print(f"  Sesion: {langfuse.session_id}")
        print(f"  Dashboard: {langfuse.host}")

    print(f"\n{'='*60}")
    print(f"  Evaluacion completada: {len(resultados)} consultas")
    print(f"{'='*60}")


def _es_finito(v) -> bool:
    """True si v es un número finito (descarta None, NaN, inf y no-numéricos)."""
    return isinstance(v, (int, float)) and math.isfinite(v)


def guardar_informe_local(resultados: list, escenario_nombre: str, timestamp: str, preguntas_by_id: dict):
    """Guarda un reporte Markdown + JSON en la carpeta del escenario.

    Data-driven: las columnas de métricas se descubren de `r.scores` (sin hardcodear).
    NaN = error/inválido => se muestra `N/A`, se cuenta como error y NUNCA se promedia como 0.
    Resúmenes segmentados por `(target, mode)` y por `(target, tipo)`.
    Archivos con timestamp para no pisar corridas previas.
    """
    import json
    from collections import defaultdict

    escenario_dir = DATASETS_DIR / escenario_nombre
    escenario_dir.mkdir(parents=True, exist_ok=True)

    def _tipo(r):
        pid = getattr(r, "pregunta_id", None)
        return getattr(r, "tipo", None) or (preguntas_by_id.get(pid) if pid else None) or "—"

    # 1. Descubrir el set de métricas presentes (excluyendo la clave _errors).
    metric_names = set()
    for r in resultados:
        for k in (getattr(r, "scores", {}) or {}):
            if k != "_errors":
                metric_names.add(k)
    metric_names = sorted(metric_names)

    # 2. Guardar JSON.
    json_data = []
    for r in resultados:
        scores = getattr(r, "scores", {}) or {}
        json_scores = {}
        for m in metric_names:
            if m in scores:
                v = scores[m]
                json_scores[m] = float(v) if _es_finito(v) else None  # NaN => null
        json_data.append({
            "target": r.target_name,
            "mode": r.mode,
            "pregunta_id": getattr(r, "pregunta_id", None),
            "tipo": _tipo(r),
            "question": r.question,
            "answer": r.answer,
            "latency_ms": r.latency_ms,
            "scores": json_scores,
            "error": r.error,
        })

    json_path = escenario_dir / f"resultados_{escenario_nombre}_{timestamp}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=2, ensure_ascii=False)

    # 3. Acumuladores para resúmenes (por grupo: target/mode y target/tipo).
    def _nuevo_grupo():
        return {
            "queries": 0,
            "errores": 0,
            "latency_total": 0.0,
            "metric_sum": defaultdict(float),
            "metric_finite": defaultdict(int),
        }

    def _acumular(stats, key, r):
        g = stats[key]
        g["queries"] += 1
        g["latency_total"] += (r.latency_ms or 0.0)
        scores = getattr(r, "scores", {}) or {}
        # Error si: r.error explícito, o alguna métrica presente vino NaN.
        nan_heavy = any(m in scores and not _es_finito(scores[m]) for m in metric_names)
        if r.error or nan_heavy:
            g["errores"] += 1
        for m in metric_names:
            if m in scores and _es_finito(scores[m]):
                g["metric_sum"][m] += float(scores[m])
                g["metric_finite"][m] += 1

    stats_mode = defaultdict(_nuevo_grupo)
    stats_tipo = defaultdict(_nuevo_grupo)
    for r in resultados:
        _acumular(stats_mode, (r.target_name, r.mode), r)
        _acumular(stats_tipo, (r.target_name, _tipo(r)), r)

    def _fila_resumen(label, g):
        avg_lat = g["latency_total"] / max(g["queries"], 1)
        celdas = [label]
        for m in metric_names:
            n = g["metric_finite"].get(m, 0)
            celdas.append(f"{g['metric_sum'][m] / n:.2f}" if n > 0 else "—")
        celdas.extend([str(g["queries"]), str(g["errores"]), f"{avg_lat:.0f}ms"])
        return "| " + " | ".join(celdas) + " |"

    def _tabla_resumen(titulo, primera_col, stats):
        lines = [f"### {titulo}"]
        header_metrics = " | ".join(metric_names)
        sep_metrics = " | ".join([":---:"] * len(metric_names))
        if metric_names:
            lines.append(f"| {primera_col} | {header_metrics} | Consultas | Errores | Latencia prom |")
            lines.append(f"| :--- | {sep_metrics} | :---: | :---: | :---: |")
        else:
            lines.append(f"| {primera_col} | Consultas | Errores | Latencia prom |")
            lines.append(f"| :--- | :---: | :---: | :---: |")
        for key, g in sorted(stats.items()):
            label = " / ".join(str(x) for x in key)
            lines.append(_fila_resumen(label, g))
        return lines

    # 4. Construir Markdown.
    md = []
    md.append(f"# Informe de Evaluación — Escenario: {escenario_nombre}")
    md.append(f"Generado el: `{timestamp}`\n")
    md.append(f"Métricas evaluadas: {', '.join(metric_names) if metric_names else '(ninguna)'}\n")

    md.append("## Resumen Estadístico\n")
    md.extend(_tabla_resumen("Por Target / Modo", "Target / Modo", stats_mode))
    md.append("")
    md.extend(_tabla_resumen("Por Target / Tipo", "Target / Tipo", stats_tipo))

    md.append("\n## Detalle de Consultas\n")
    for i, r in enumerate(resultados, 1):
        scores = getattr(r, "scores", {}) or {}
        md.append(f"### {i}. {r.question}")
        md.append(f"**Target / Modo:** `{r.target_name} / {r.mode}` | **Tipo:** `{_tipo(r)}`  ")
        partes_metricas = []
        for m in metric_names:
            if m in scores:
                v = scores[m]
                partes_metricas.append(f"{m}: `{v:.2f}`" if _es_finito(v) else f"{m}: `N/A`")
        linea = f"**Latencia:** `{r.latency_ms:.0f}ms`"
        if partes_metricas:
            linea += " | " + " | ".join(partes_metricas)
        md.append(linea + "\n")

        if r.error:
            md.append(f"> [!CAUTION]\n> **Error:** {r.error}\n")
        else:
            md.append(f"**Respuesta:**\n{r.answer}\n")
        md.append("---")

    md_path = escenario_dir / f"resultados_{escenario_nombre}_{timestamp}.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    print(f"\n[OK] Informe local guardado en:")
    print(f"  - Markdown: [{md_path.name}](file://{md_path})")
    print(f"  - JSON: [{json_path.name}](file://{json_path})")


def main():
    parser = argparse.ArgumentParser(description="RAG Evaluation Runner")
    parser.add_argument("escenario", help="Nombre del escenario en datasets/<nombre>/")
    parser.add_argument("--target", help="Filtrar targets (separados por coma): lightrag,llamaindex,langchain,graphrag_ms")
    parser.add_argument("--dry-run", action="store_true", help="Solo mostrar que se ejecutaria")
    parser.add_argument("--skip-upload", action="store_true", help="Saltar la subida de documentos")
    parser.add_argument("--skip-reindex", action="store_true", help="Saltar la reindexacion")
    parser.add_argument("--no-langfuse", action="store_true", help="Desactivar el reporte a Langfuse")

    args = parser.parse_args()
    cfg = cargar_config()

    filtro = args.target.split(",") if args.target else None
    targets = crear_targets(cfg, filtro)

    if not targets:
        print("[ERROR] No hay targets para ejecutar. Verificá config.yaml o el filtro --target.")
        sys.exit(1)

    # LangFuse reporter
    langfuse = None
    if cfg.get("langfuse_ok") and not args.dry_run and not args.no_langfuse:
        lf = cfg["langfuse"]
        langfuse = LangFuseReporter(
            public_key=lf["public_key"],
            secret_key=lf["secret_key"],
            host=lf["host"],
        )

    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    asyncio.run(
        ejecutar_escenario(
            escenario_nombre=args.escenario,
            targets=targets,
            langfuse=langfuse,
            cfg=cfg,
            timestamp=timestamp,
            dry_run=args.dry_run,
            skip_upload=args.skip_upload,
            skip_reindex=args.skip_reindex,
        )
    )


if __name__ == "__main__":
    main()
