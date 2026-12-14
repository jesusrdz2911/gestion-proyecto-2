"""Acceso a PostgreSQL (Supabase) y bitácora de auditoría."""
import unicodedata

import psycopg
from psycopg.rows import dict_row


def conectar(url: str):
    return psycopg.connect(url, autocommit=True, row_factory=dict_row)


def norm(texto: str) -> str:
    """Minúsculas, sin acentos y sin espacios extra (para comparar nombres)."""
    t = unicodedata.normalize("NFKD", texto or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    return " ".join(t.lower().replace(".", " ").split())


def bitacora(db, now, evento, entidad=None, entidad_id=None, medico_id=None, detalle=None):
    db.execute(
        "insert into bitacora (ts, evento, entidad, entidad_id, medico_id, detalle) "
        "values (%s,%s,%s,%s,%s,%s)",
        (now, evento, entidad, None if entidad_id is None else str(entidad_id), medico_id, detalle),
    )
