"""Proceso 2: PDFs de laboratorio -> paciente -> aviso privado al médico tratante."""
import io
import re

from pypdf import PdfReader

from .db import bitacora, norm
from .notif import enviar_interno, notificar_medico

_RE_NOMBRE = re.compile(r"(?:paciente|nombre(?: del paciente)?)\s*[:\-]\s*(.+)", re.I)
_RE_FOLIO = re.compile(r"(?:folio|id(?: de)? paciente|id|expediente)\s*[:\-]\s*([A-Za-z0-9\-_/]+)", re.I)
_RE_ESTUDIO = re.compile(r"(?:tipo de estudio|estudio|prueba|análisis|analisis)\s*[:\-]\s*(.+)", re.I)


def extraer_datos_pdf(pdf: bytes) -> dict:
    """Extrae nombre, folio y tipo de estudio del texto del PDF (sin IA: reglas auditables)."""
    texto = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(pdf)).pages)
    def uno(rx):
        m = rx.search(texto)
        return m.group(1).strip() if m else None
    return {"nombre": uno(_RE_NOMBRE), "folio": uno(_RE_FOLIO), "estudio": uno(_RE_ESTUDIO)}


def _identificar(db, datos):
    if datos["folio"]:
        p = db.execute("select * from pacientes where lower(folio)=lower(%s)", (datos["folio"],)).fetchone()
        if p:
            return p, None
    if datos["nombre"]:
        n = norm(datos["nombre"])
        coinc = [p for p in db.execute("select * from pacientes").fetchall() if norm(p["nombre"]) == n]
        if len(coinc) == 1:
            return coinc[0], None
        if len(coinc) > 1:
            return None, "Nombre ambiguo: varios pacientes coinciden y no hay folio válido"
    return None, "No se encontró paciente con el folio/nombre del PDF"


def _medico_tratante(db, paciente_id, now):
    """Médico de la próxima cita; si no hay, el de la última cita."""
    c = db.execute("select medico_id from citas where paciente_id=%s and estado in ('Agendada','Confirmada') "
                   "and inicio >= %s order by inicio limit 1", (paciente_id, now)).fetchone()
    if not c:
        c = db.execute("select medico_id from citas where paciente_id=%s and estado in ('Agendada','Confirmada') "
                       "order by inicio desc limit 1", (paciente_id,)).fetchone()
    return c["medico_id"] if c else None


def _sin_asignar(db, cfg, buzon, clave, correo, nombre, pdf, motivo, now):
    db.execute("insert into resultados_sin_asignar (clave_origen, remitente, archivo_nombre, motivo, pdf, recibido_at) "
               "values (%s,%s,%s,%s,%s,%s) on conflict do nothing", (clave, correo.remitente, nombre, motivo, pdf, now))
    bitacora(db, now, "resultado_sin_asignar", "resultado", clave, detalle=motivo)
    # La Directora solo recibe metadatos, nunca el contenido clínico
    enviar_interno(db, cfg, buzon, "directora", cfg.directora_email, "Resultado de laboratorio sin asignar",
                   f"Archivo '{nombre}' de {correo.remitente} no pudo asignarse: {motivo}. Requiere revisión manual.", now)


def procesar_resultado(db, cfg, buzon, correo, now):
    estados = []
    for nombre, pdf in correo.adjuntos:
        clave = f"{correo.message_id}#{nombre}"
        if db.execute("select 1 from resultados where clave_origen=%s union select 1 from resultados_sin_asignar "
                      "where clave_origen=%s", (clave, clave)).fetchone():
            estados.append("duplicado")
            continue
        bitacora(db, now, "pdf_recibido", "resultado", clave, detalle=f"de {correo.remitente}")
        try:
            datos = extraer_datos_pdf(pdf)
        except Exception as exc:
            _sin_asignar(db, cfg, buzon, clave, correo, nombre, pdf, f"PDF ilegible: {exc}", now)
            estados.append("ilegible")
            continue
        paciente, motivo = _identificar(db, datos)
        if not paciente:
            _sin_asignar(db, cfg, buzon, clave, correo, nombre, pdf, motivo, now)
            estados.append("sin_paciente")
            continue
        medico_id = _medico_tratante(db, paciente["id"], now)
        if not medico_id:
            _sin_asignar(db, cfg, buzon, clave, correo, nombre, pdf, "El paciente no tiene citas ni médico tratante", now)
            estados.append("sin_medico")
            continue
        r = db.execute(
            "insert into resultados (paciente_id, medico_id, tipo_estudio, archivo_nombre, pdf, clave_origen, recibido_at) "
            "values (%s,%s,%s,%s,%s,%s,%s) returning id",
            (paciente["id"], medico_id, datos["estudio"], nombre, pdf, clave, now)).fetchone()
        bitacora(db, now, "resultado_asignado", "resultado", r["id"], medico_id,
                 f"paciente {paciente['id']} - {datos['estudio']}")
        estado = notificar_medico(
            db, cfg, buzon, medico_id, f"Resultado de laboratorio: {paciente['nombre']}",
            f"Se recibió el estudio '{datos['estudio']}' de su paciente {paciente['nombre']} (folio {paciente['folio']}). "
            "El PDF va adjunto y solo usted tiene acceso.", now, r["id"])
        estados.append(estado)
    return estados
