"""Garante a fronteira Environment/Agent (ADR-0001): nenhum modulo de agente
pode ler um atributo privado de outro objeto (ex.: o Environment). Acessar um
atributo privado do proprio agente (self._algo, mesmo encadeado como
self._belief._map) e permitido -- e o estado interno dele.

# ponytail: deteccao estatica via ast, nao pega getattr(obj, "_grid") dinamico;
# upgrade se algum agente comecar a usar getattr/setattr com nomes privados.
"""

import ast
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
AGENT_MODULES = ["simple_reflex_agent.py", "model_based_agent.py"]


def _is_rooted_at_self(node: ast.AST) -> bool:
    """True se `node` for `self`, ou uma cadeia de atributos que comeca em `self`
    (ex.: `self._belief._map`) -- ou seja, estado do proprio agente, nao de outro objeto."""
    while isinstance(node, ast.Attribute):
        node = node.value
    return isinstance(node, ast.Name) and node.id == "self"


def find_private_attribute_violations(source: str) -> list[str]:
    tree = ast.parse(source)
    violations = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Attribute) and node.attr.startswith("_") and not node.attr.startswith("__")):
            continue
        if not _is_rooted_at_self(node.value):
            violations.append(node.attr)
    return violations


def test_detector_allows_self_private_attributes_but_flags_others():
    source = """
class Agent:
    def choose_action(self, percept):
        known = self._map.get((0, 0))  # estado do proprio agente: ok
        return known
"""
    assert find_private_attribute_violations(source) == []

    leaking_source = """
class Agent:
    def choose_action(self, percept, environment):
        return environment._grid[0][0]  # le estado real do ambiente: violacao
"""
    assert find_private_attribute_violations(leaking_source) == ["_grid"]


def test_detector_allows_nested_access_to_the_agent_s_own_state():
    source = """
class Agent:
    def choose_action(self, percept):
        return self._belief._map.get((0, 0))  # ainda e estado do proprio agente: ok
"""
    assert find_private_attribute_violations(source) == []


def test_agent_modules_never_touch_a_private_attribute_of_another_object():
    for filename in AGENT_MODULES:
        path = SRC_DIR / filename
        if not path.exists():
            continue  # implementado em ticket futuro (03/04)
        violations = find_private_attribute_violations(path.read_text())
        assert violations == [], f"{filename} acessa atributo privado de outro objeto: {violations}"
