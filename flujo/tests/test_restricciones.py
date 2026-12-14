"""RNF-03 (presupuesto) y RNF-04 (sin credenciales en el repositorio)."""
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def test_rnf03_costo_mensual_dentro_del_techo():
    c = json.loads((RAIZ / "flujo" / "costos.json").read_text(encoding="utf-8"))
    total = sum(s["mxn_mes"] for s in c["servicios_elegidos"])
    assert total <= 800.00, f"Costo mensual {total} MXN supera el techo de 800"
    contingencia = total + sum(s["mxn_mes"] for s in c["escenario_contingencia_extra"])
    assert contingencia <= 800.00, f"Escenario de contingencia {contingencia} MXN supera el techo"


def test_rnf04_sin_credenciales_en_texto_plano():
    patrones = [
        re.compile(r"""(password|passwd|clave|secret|token|api[_-]?key)\s*[:=]\s*["'][^"'\s${][^"']{5,}["']""", re.I),
        re.compile(r"postgres(ql)?://[^:@\s]+:[^@\s${]+@"),
        re.compile(r"\b(ghp|github_pat|sk|AKIA)[_A-Za-z0-9]{16,}"),
    ]
    sospechosos = []
    for p in RAIZ.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "__pycache__" in p.parts or p.suffix in {".pyc", ".pdf", ".zip"}:
            continue
        if p.name == "test_restricciones.py":
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for rx in patrones:
            if rx.search(txt):
                sospechosos.append(str(p.relative_to(RAIZ)))
    assert not sospechosos, f"Posibles credenciales en: {sospechosos}"
