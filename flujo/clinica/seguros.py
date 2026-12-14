"""Proceso 3: autorización de aseguradora 48 h antes; aviso de pago directo."""
import re

from .citas import _fmt, liberar_cita, parsear_clave_valor
from .db import bitacora
from .notif import enviar_paciente


def verificar_autorizaciones(db, cfg, buzon, now):
    """RF-07 / RF-08. Encadenado: lee las citas que creó o reasignó el Proceso 1."""
    citas = db.execute(
        "select c.* from citas c join pacientes p on p.id=c.paciente_id "
        "where p.tiene_seguro and c.estado in ('Agendada','Confirmada') and c.seguro_verificado_at is null "
        "and c.inicio > %s and c.inicio - make_interval(secs => %s) <= %s order by c.inicio",
        (now, cfg.seguro_horas * 3600, now)).fetchall()
    for c in citas:
        p = db.execute("select * from pacientes where id=%s", (c["paciente_id"],)).fetchone()
        auth = db.execute("select folio_autorizacion from autorizaciones where cita_id=%s or "
                          "(cita_id is null and paciente_id=%s) order by id desc limit 1", (c["id"], p["id"])).fetchone()
        if auth:
            db.execute("update citas set estado_seguro='Autorizada', seguro_verificado_at=%s where id=%s", (now, c["id"]))
            bitacora(db, now, "seguro_autorizada", "cita", c["id"], c["medico_id"], auth["folio_autorizacion"])
            continue
        try:
            enviar_paciente(db, cfg, buzon, p, f"Autorización de su aseguradora pendiente - cita #{c['id']}",
                            f"Su aseguradora ({p['aseguradora'] or 'sin especificar'}) aún no autoriza su consulta del {_fmt(c['inicio'], cfg)}. "
                            f"Responda PAGO DIRECTO {c['id']} si cubrirá la consulta usted mismo, o REAGENDAR {c['id']} para cambiarla.", now)
        except Exception as exc:
            bitacora(db, now, "error_envio", "cita", c["id"], c["medico_id"], str(exc))
            continue
        db.execute("update citas set estado_seguro='Pendiente de autorización', seguro_verificado_at=%s, "
                   "aviso_pago_enviado_at=%s where id=%s", (now, now, c["id"]))
        bitacora(db, now, "seguro_pendiente_aviso_pago", "cita", c["id"], c["medico_id"])


def procesar_autorizacion(db, cfg, buzon, correo, now):
    """Correo de la aseguradora: folio: ..., paciente_folio: ... (o correo del paciente), cita: ... (opcional)."""
    d = parsear_clave_valor(correo.cuerpo)
    folio_aut = d.get("folio_autorizacion") or d.get("autorizacion")
    ref = d.get("paciente_folio") or d.get("folio_paciente") or d.get("paciente")
    p = None
    if ref:
        p = db.execute("select * from pacientes where lower(folio)=lower(%s) or lower(email)=lower(%s)", (ref, ref)).fetchone()
    if not (folio_aut and p):
        bitacora(db, now, "autorizacion_no_identificada", detalle=f"de {correo.remitente}")
        return "no_identificada"
    cita_id = int(d["cita"]) if d.get("cita", "").isdigit() else None
    db.execute("insert into autorizaciones (paciente_id, cita_id, folio_autorizacion, recibida_at) values (%s,%s,%s,%s)",
               (p["id"], cita_id, folio_aut, now))
    bitacora(db, now, "autorizacion_recibida", "paciente", p["id"], detalle=folio_aut)
    # si ya se había avisado pago directo, actualizamos el estatus
    db.execute("update citas set estado_seguro='Autorizada' where paciente_id=%s and estado_seguro='Pendiente de autorización' "
               "and inicio > %s and (%s::int is null or id=%s)", (p["id"], now, cita_id, cita_id))
    return "registrada"


def procesar_respuesta_pago(db, cfg, buzon, correo, now):
    texto = (correo.asunto + " " + correo.cuerpo).upper()
    m = re.search(r"(PAGO DIRECTO|REAGENDAR)\s*#?(\d+)", texto)
    if not m:
        return "sin_cita"
    cita = db.execute("select c.* from citas c join pacientes p on p.id=c.paciente_id where c.id=%s and p.email=%s",
                      (int(m.group(2)), correo.remitente)).fetchone()
    if not cita:
        return "sin_cita"
    p = db.execute("select * from pacientes where id=%s", (cita["paciente_id"],)).fetchone()
    if m.group(1) == "PAGO DIRECTO":
        db.execute("update citas set estado_seguro='Pago directo confirmado' where id=%s", (cita["id"],))
        bitacora(db, now, "pago_directo_confirmado", "cita", cita["id"], cita["medico_id"])
        enviar_paciente(db, cfg, buzon, p, f"Pago directo confirmado - cita #{cita['id']}", "Gracias, su cita se mantiene con pago directo.", now)
        return "pago_directo"
    liberar_cita(db, cfg, buzon, cita, "Cancelada", now)
    enviar_paciente(db, cfg, buzon, p, f"Cita #{cita['id']} liberada", "Su cita fue liberada. Envíe una nueva solicitud para reagendar.", now)
    return "reagendar"
