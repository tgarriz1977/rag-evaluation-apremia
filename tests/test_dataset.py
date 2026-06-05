from eval.dataset import cargar_escenario

TIPOS_VALIDOS = {
    "extraccion-exacta",
    "sumarizacion",
    "comparacion",
    "compleja",
    "con-trampa",
}


def test_pregunta_tiene_reference_y_tipo():
    esc = cargar_escenario("evaluacion-inicial")
    p = esc.preguntas[0]
    assert getattr(p, "respuesta_esperada", None)
    assert getattr(p, "tipo", None)
    assert getattr(p, "id", None)
    assert getattr(p, "pregunta", None)
    # Stronger assertion: first question's tipo must be one of the known categories
    assert p.tipo in TIPOS_VALIDOS, f"tipo '{p.tipo}' no es una categoría conocida"
    # First question in preguntas.yaml is ext-001 (extraccion-exacta)
    assert p.tipo == "extraccion-exacta"
