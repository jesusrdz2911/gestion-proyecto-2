"""Envío de mensajes: pacientes (con Aviso de Privacidad) y médicos (con cola por horario)."""
from datetime import datetime, timedelta

from .db import bitacora

AVISO_TEXTO = (
    "\n\n---\nAVISO DE PRIVACIDAD: {clinica} trata sus datos personales y de salud conforme a la "
    "Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP). "
    "Consulte el aviso completo en: {url}"
)


def enviar_paciente(db, cfg, buzon, paciente, asunto, cuerpo, now):
    """Todo primer mensaje a un paciente incluye el Aviso de Privacidad (RF-09) y deja acuse."""
    incluye_aviso = paciente["aviso_privacidad_enviado_at"] is None
    if incluye_aviso:
        cuerpo += AVISO_TEXTO.format(clinica=cfg.clinica, url=cfg.aviso_url)
    buzon.enviar(paciente["email"], asunto, cuerpo)
    if incluye_aviso:
        db.execute("update pacientes set aviso_privacidad_enviado_at=%s where id=%s", (now, paciente["id"]))
        paciente["aviso_privacidad_enviado_at"] = now
        bitacora(db, now, "aviso_privacidad_enviado", "paciente", paciente["id"], detalle=f"acuse: {asunto}")
    db.execute(
        "insert into notificaciones (destinatario_tipo, destinatario_email, asunto, cuerpo, estado, enviado_en, creado_en) "
        "values ('paciente',%s,%s,%s,'Enviado',%s,%s)",
        (paciente["email"], asunto, cuerpo, now, now),
    )


def enviar_interno(db, cfg, buzon, tipo, email, asunto, cuerpo, now):
    """Avisos a Directora o Recepción (nunca llevan contenido clínico)."""
    buzon.enviar(email, asunto, cuerpo)
    db.execute(
        "insert into notificaciones (destinatario_tipo, destinatario_email, asunto, cuerpo, estado, enviado_en, creado_en) "
        "values (%s,%s,%s,%s,'Enviado',%s,%s)",
        (tipo, email, asunto, cuerpo, now, now),
    )


# ------------------------------------------------------------------ médicos: horario laboral (RF-10)
def en_turno(db, cfg, medico_id, now) -> bool:
    local = now.astimezone(cfg.tz)
    h = db.execute(
        "select hora_inicio, hora_fin from horarios where medico_id=%s and dia_semana=%s",
        (medico_id, local.weekday()),
    ).fetchone()
    return bool(h and h["hora_inicio"] <= local.time() < h["hora_fin"])


def proximo_turno(db, cfg, medico_id, now) -> datetime:
    """Inicio del siguiente turno del médico (hoy si todavía no empieza)."""
    local = now.astimezone(cfg.tz)
    for d in range(0, 9):
        dia = local + timedelta(days=d)
        h = db.execute(
            "select hora_inicio from horarios where medico_id=%s and dia_semana=%s",
            (medico_id, dia.weekday()),
        ).fetchone()
        if not h:
            continue
        inicio = datetime.combine(dia.date(), h["hora_inicio"], tzinfo=cfg.tz)
        if inicio > now:
            return inicio
    raise ValueError(f"El médico {medico_id} no tiene turnos configurados")


def notificar_medico(db, cfg, buzon, medico_id, asunto, cuerpo, now, resultado_id=None):
    """Envía en turno; fuera de turno queda 'Encolado' hasta la entrada del siguiente turno."""
    medico = db.execute("select * from medicos where id=%s", (medico_id,)).fetchone()
    adj = _adjunto(db, resultado_id)
    if en_turno(db, cfg, medico_id, now):
        buzon.enviar(medico["email"], asunto, cuerpo, adj)
        db.execute(
            "insert into notificaciones (destinatario_tipo, destinatario_email, medico_id, asunto, cuerpo, resultado_id, estado, enviado_en, creado_en) "
            "values ('medico',%s,%s,%s,%s,%s,'Enviado',%s,%s)",
            (medico["email"], medico_id, asunto, cuerpo, resultado_id, now, now),
        )
        return "Enviado"
    liberar = proximo_turno(db, cfg, medico_id, now)
    db.execute(
        "insert into notificaciones (destinatario_tipo, destinatario_email, medico_id, asunto, cuerpo, resultado_id, estado, liberar_en, creado_en) "
        "values ('medico',%s,%s,%s,%s,%s,'Encolado',%s,%s)",
        (medico["email"], medico_id, asunto, cuerpo, resultado_id, liberar, now),
    )
    bitacora(db, now, "notificacion_encolada", "medico", medico_id, medico_id, f"liberar_en={liberar.isoformat()}")
    return "Encolado"


def liberar_cola(db, cfg, buzon, now):
    """Entrega lo encolado cuya hora llegó, solo si el médico está en turno."""
    pendientes = db.execute(
        "select * from notificaciones where estado='Encolado' and liberar_en <= %s order by id", (now,)
    ).fetchall()
    for n in pendientes:
        if not en_turno(db, cfg, n["medico_id"], now):
            db.execute("update notificaciones set liberar_en=%s where id=%s",
                       (proximo_turno(db, cfg, n["medico_id"], now), n["id"]))
            continue
        try:
            buzon.enviar(n["destinatario_email"], n["asunto"], n["cuerpo"], _adjunto(db, n["resultado_id"]))
        except Exception as exc:  # se reintenta en el siguiente ciclo
            bitacora(db, now, "error_envio", "notificacion", n["id"], n["medico_id"], str(exc))
            continue
        db.execute("update notificaciones set estado='Enviado', enviado_en=%s where id=%s", (now, n["id"]))
        bitacora(db, now, "notificacion_liberada", "notificacion", n["id"], n["medico_id"])


def _adjunto(db, resultado_id):
    if not resultado_id:
        return None
    r = db.execute("select archivo_nombre, pdf from resultados where id=%s", (resultado_id,)).fetchone()
    return [(r["archivo_nombre"] or "resultado.pdf", bytes(r["pdf"]))]
