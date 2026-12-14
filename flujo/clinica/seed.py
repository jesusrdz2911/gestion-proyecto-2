"""Carga el catálogo (sucursales, médicos, horarios) desde flujo/datos/*.csv. Datos ficticios."""
import csv
import os
import sys
from pathlib import Path

from .db import conectar

DATOS = Path(__file__).resolve().parent.parent / "datos"


def cargar(db, carpeta=DATOS):
    with open(carpeta / "horarios.csv", newline="", encoding="utf-8") as f:
        horarios = list(csv.DictReader(f))
    for s in sorted({h["sucursal"] for h in horarios}):
        db.execute("insert into sucursales (nombre) values (%s) on conflict do nothing", (s,))
    with open(carpeta / "medicos.csv", newline="", encoding="utf-8") as f:
        for m in csv.DictReader(f):
            db.execute("insert into medicos (id, nombre, email, especialidad) values (%s,%s,%s,%s) "
                       "on conflict (id) do update set nombre=excluded.nombre, email=excluded.email",
                       (m["id"], m["nombre"], m["email"], m["especialidad"]))
    db.execute("select setval(pg_get_serial_sequence('medicos','id'), (select max(id) from medicos))")
    for h in horarios:
        db.execute("insert into horarios values (%s,%s,%s,%s,%s) on conflict (medico_id, dia_semana) do update "
                   "set sucursal=excluded.sucursal, hora_inicio=excluded.hora_inicio, hora_fin=excluded.hora_fin",
                   (h["medico_id"], h["dia_semana"], h["sucursal"], h["hora_inicio"], h["hora_fin"]))


if __name__ == "__main__":
    cargar(conectar(os.environ["DATABASE_URL"]))
    print("catálogo cargado")
    sys.exit(0)
