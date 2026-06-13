"""Sweep runner standalone (ADR-003): barre la matriz de configs SIN LLM en el medio.
Secuencial a propósito (el 4B compartido es el cuello de botella). Checkpoint por config_id.
NO toca runner.py: orquesta directo GenericTarget + eval.retrieval."""
import argparse
import asyncio
import hashlib
import json
import time
from itertools import product
from pathlib import Path

import httpx
import yaml

from .dataset import DATASETS_DIR, cargar_escenario
from .retrieval import agregar, score_pregunta
from .targets.generic_target import GenericTarget


def expandir(dims: dict) -> list[dict]:
    keys = list(dims)
    cfgs = [dict(zip(keys, v)) for v in product(*(dims[k] for k in keys))]
    cfgs.sort(key=lambda c: (str(c.get("corpus_variant", "")), c.get("chunk_size", 0),
                             c.get("chunk_overlap", 0), c.get("k", 0)))
    return cfgs


def config_id(cfg: dict) -> str:
    return hashlib.sha1(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:10]
