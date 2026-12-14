import io
import os
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from reportlab.pdfgen import canvas

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from clinica.config import Config  # noqa: E402
from clinica.db import conectar  # noqa: E402
from clinica.mail import BuzonMemoria, Correo  # noqa: E402
from clinica.seed import cargar  # noqa: E402

MX = ZoneInfo("America/Mexico_City")
URL = os.environ.get("TEST_DATABASE_URL", "postgresql://pguser@/clinica_test?host=/tmp&port=5433")


def t(dia, hora=0, minuto=0, mes=12, anio=2026):
    return datetime(anio, mes, dia, hora, minuto, tzinfo=MX)


@pytest.fixture
def db():
    conn = conectar(URL)
    conn.execute("drop schema public cascade")
    conn.execute("create schema public")
    conn.execute((RAIZ / "schema.sql").read_text(encoding="utf-8"))
    cargar(conn)
    yield conn
    conn.close()


@pytest.fixture
def cfg():
    return Config()


@pytest.fixture
def buzon():
    return BuzonMemoria()


_contador = {"n": 0}


def solicitud(buzon, paciente, correo, medico, sucursal, fecha, hora, **extra):
    _contador["n"] += 1
    cuerpo = (f"paciente: {paciente}\ncorreo: {correo}\nmedico: {medico}\nsucursal: {sucursal}\n"
              f"fecha: {fecha}\nhora: {hora}\n" + "".join(f"{k}: {v}\n" for k, v in extra.items()))
    buzon.entrada.append(Correo(f"<sol-{_contador['n']}@test>", correo, "SOLICITUD CITA", cuerpo))


def correo(buzon, remitente, asunto, cuerpo="", adjuntos=None):
    _contador["n"] += 1
    buzon.entrada.append(Correo(f"<m-{_contador['n']}@test>", remitente, asunto, cuerpo, adjuntos or []))


def pdf_resultado(nombre, folio, estudio):
    b = io.BytesIO()
    c = canvas.Canvas(b)
    c.drawString(72, 780, "Laboratorio Clínico Ficticio S.A.")
    c.drawString(72, 750, f"Paciente: {nombre}")
    c.drawString(72, 730, f"Folio: {folio}")
    c.drawString(72, 710, f"Estudio: {estudio}")
    c.drawString(72, 690, "Resultado: dentro de parámetros (dato inventado)")
    c.save()
    return b.getvalue()
