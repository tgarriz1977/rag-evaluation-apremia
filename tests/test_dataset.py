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


def test_pregunta_retrieval_campos():
    from eval.dataset import Pregunta
    p = Pregunta(id="cf-x", pregunta="¿?", tipo="retrieval",
                 articulos_esperados=["157", "184-bis"], tema="prescripcion")
    assert p.articulos_esperados == ["157", "184-bis"] and p.tema == "prescripcion"


def test_pregunta_clasica_sigue_valida():
    from eval.dataset import Pregunta
    p = Pregunta(id="ext-1", pregunta="¿?", tipo="extraccion-exacta", respuesta_esperada="X")
    assert p.articulos_esperados is None
