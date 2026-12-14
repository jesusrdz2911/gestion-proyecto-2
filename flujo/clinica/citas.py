"""Proceso 1: citas, recordatorio 24 h, lista de espera a las 3 h."""
import re
from datetime import datetime, timedelta

from .db import bitacora, norm
from .notif import enviar_paciente

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
FORMATOS_FECHA = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")


def parsear_clave_valor(cuerpo: str) -> dict:
    datos = {}
    for linea in cuerpo.splitlines():
        m = re.match(r"\s*([^:=]+?)\s*[:=]\s*(.+?)\s*$", linea)
        if m:
            datos[norm(m.group(1)).replace(" ", "_")] = m.group(2)
    return datos


def _fecha(txt):
    for f in FORMATOS_FECHA:
        try:
            return datetime.strptime(txt.strip(), f).date()
        except ValueError:
            pass
    raise ValueError(f"fecha no válida: {txt!r}")


def _hora(txt):
    return datetime.strptime(txt.strip().replace(".", ":")[:5], "%H:%M").time()


def _si(txt):
    return norm(txt or "") in ("si", "sí", "s", "true", "1", "yes")


def _fmt(dt, cfg):
    l = dt.astimezone(cfg.tz)
    return f"{DIAS[l.weekday()]} {l:%d/%m/%Y} a las {l:%H:%M}"


# --------------------------------------------------------------------- reglas de agenda
def hay_choque(db, cfg, medico_id, ini, fin):
    """RF-02: cada cita reserva un margen de 10 min libre antes y después."""
    return db.execute(
        "select 1 from citas where medico_id=%s and estado not like 'Cancelada%%' "
        "and %s < fin + make_interval(mins => %s) and %s + make_interval(mins => %s) > inicio limit 1",
        (medico_id, ini, cfg.buffer_min, fin, cfg.buffer_min),
    ).fetchone() is not None


def horario_dia(db, medico_id, dia_semana):
    return db.execute("select * from horarios where medico_id=%s and dia_semana=%s",
                      (medico_id, dia_semana)).fetchone()


def proximo_hueco(db, cfg, medico_id, sucursal, desde, dias=21):
    """Primer hueco libre del médico en esa sucursal, a partir de 'desde'."""
    dur = timedelta(minutes=cfg.duracion_cita_min)
    paso = timedelta(minutes=cfg.duracion_cita_min + cfg.buffer_min)
    base = desde.astimezone(cfg.tz)
    for d in range(dias):
        dia = (base + timedelta(days=d)).date()
        h = horario_dia(db, medico_id, dia.weekday())
        if not h or h["sucursal"] != sucursal:
            continue
        t = datetime.combine(dia, h["hora_inicio"], tzinfo=cfg.tz)
        fin_turno = datetime.combine(dia, h["hora_fin"], tzinfo=cfg.tz)
        while t + dur <= fin_turno:
            if t > desde and not hay_choque(db, cfg, medico_id, t, t + dur):
                return t
            t += paso
    return None


def _buscar_medico(db, nombre):
    n = norm(nombre)
    for m in db.execute("select * from medicos").fetchall():
        if norm(m["nombre"]) == n or n in norm(m["nombre"]):
            return m
    return None


def _paciente(db, nombre, email, folio=None, seguro=False, aseguradora=None):
    p = db.execute("select * from pacientes where email=%s", (email,)).fetchone()
    if p:
        if seguro and not p["tiene_seguro"]:
            db.execute("update pacientes set tiene_seguro=true, aseguradora=%s where id=%s", (aseguradora, p["id"]))
            p = db.execute("select * from pacientes where id=%s", (p["id"],)).fetchone()
        return p
    return db.execute(
        "insert into pacientes (nombre, email, folio, tiene_seguro, aseguradora) values (%s,%s,%s,%s,%s) returning *",
        (nombre, email, folio, seguro, aseguradora),
    ).fetchone()


# --------------------------------------------------------------------- solicitud de cita
def procesar_solicitud(db, cfg, buzon, correo, now):
    d = parsear_clave_valor(correo.cuerpo)
    email = d.get("correo") or d.get("email") or correo.remitente
    paciente = _paciente(db, d.get("paciente", correo.remitente), email, d.get("folio"),
                         _si(d.get("seguro")), d.get("aseguradora"))
    bitacora(db, now, "solicitud_recibida", "paciente", paciente["id"], detalle=correo.asunto)

    medico = _buscar_medico(db, d.get("medico", ""))
    if not medico:
        enviar_paciente(db, cfg, buzon, paciente, "No pudimos agendar su cita",
                        f"No encontramos al médico solicitado ({d.get('medico', 'sin nombre')}). "
                        "Por favor indique el nombre completo del especialista.", now)
        return "medico_no_encontrado"

    try:
        fecha, hora = _fecha(d["fecha"]), _hora(d["hora"])
    except (KeyError, ValueError) as exc:
        enviar_paciente(db, cfg, buzon, paciente, "No pudimos agendar su cita",
                        f"Falta o es inválida la fecha/hora de su solicitud ({exc}). Formato: fecha: AAAA-MM-DD, hora: HH:MM.", now)
        return "datos_invalidos"

    sucursal = d.get("sucursal", "")
    suc_db = db.execute("select nombre from sucursales where lower(nombre)=lower(%s)", (sucursal,)).fetchone()
    if not suc_db:
        enviar_paciente(db, cfg, buzon, paciente, "No pudimos agendar su cita",
                        f"La sucursal '{sucursal}' no existe. Sucursales: " +
                        ", ".join(r["nombre"] for r in db.execute("select nombre from sucursales")), now)
        return "sucursal_invalida"
    sucursal = suc_db["nombre"]

    ini = datetime.combine(fecha, hora, tzinfo=cfg.tz)
    fin = ini + timedelta(minutes=cfg.duracion_cita_min)
    if ini <= now:
        enviar_paciente(db, cfg, buzon, paciente, "No pudimos agendar su cita", "La fecha solicitada ya pasó.", now)
        return "fecha_pasada"

    h = horario_dia(db, medico["id"], ini.weekday())

    # RF-01: el médico debe atender en esa sucursal ese día de la semana
    if not h or h["sucursal"] != sucursal:
        partes = []
        if h:
            partes.append(f"Ese {DIAS[ini.weekday()]} atiende en la sucursal {h['sucursal']} ({h['hora_inicio']:%H:%M}-{h['hora_fin']:%H:%M}).")
        else:
            partes.append(f"No atiende los {DIAS[ini.weekday()]}.")
        sig = proximo_hueco(db, cfg, medico["id"], sucursal, ini)
        if sig:
            partes.append(f"Siguiente día hábil en {sucursal}: {_fmt(sig, cfg)}.")
        enviar_paciente(db, cfg, buzon, paciente, "No pudimos agendar su cita",
                        f"{medico['nombre']} no atiende en {sucursal} el {_fmt(ini, cfg)}. " + " ".join(partes), now)
        bitacora(db, now, "cita_rechazada_sucursal", "paciente", paciente["id"], medico["id"], f"{sucursal} {ini.isoformat()}")
        return "rechazada_sucursal"

    if not (h["hora_inicio"] <= ini.timetz().replace(tzinfo=None) and fin.timetz().replace(tzinfo=None) <= h["hora_fin"]):
        sig = proximo_hueco(db, cfg, medico["id"], sucursal, ini)
        enviar_paciente(db, cfg, buzon, paciente, "No pudimos agendar su cita",
                        f"{medico['nombre']} atiende ese día de {h['hora_inicio']:%H:%M} a {h['hora_fin']:%H:%M}."
                        + (f" Próximo hueco: {_fmt(sig, cfg)}." if sig else ""), now)
        return "fuera_de_horario"

    # RF-02: margen de 10 minutos entre consultas
    if hay_choque(db, cfg, medico["id"], ini, fin):
        sig = proximo_hueco(db, cfg, medico["id"], sucursal, ini)
        if _si(d.get("lista_espera")):
            db.execute("insert into lista_espera (paciente_id, medico_id, sucursal, creada_at) values (%s,%s,%s,%s)",
                       (paciente["id"], medico["id"], sucursal, now))
            bitacora(db, now, "lista_espera_alta", "paciente", paciente["id"], medico["id"], sucursal)
            enviar_paciente(db, cfg, buzon, paciente, "Está en lista de espera",
                            f"Ese horario no está disponible. Quedó en lista de espera con {medico['nombre']} en {sucursal}; "
                            "le avisaremos si se libera un lugar.", now)
            return "lista_espera"
        enviar_paciente(db, cfg, buzon, paciente, "Horario no disponible",
                        f"El horario {_fmt(ini, cfg)} no está disponible (se reserva un descanso de {cfg.buffer_min} min entre consultas)."
                        + (f" Primer hueco libre: {_fmt(sig, cfg)}. Responda con una nueva solicitud." if sig else ""), now)
        return "horario_ocupado"

    cita = db.execute(
        "insert into citas (paciente_id, medico_id, sucursal, inicio, fin, creada_at) values (%s,%s,%s,%s,%s,%s) returning *",
        (paciente["id"], medico["id"], sucursal, ini, fin, now)).fetchone()
    bitacora(db, now, "cita_creada", "cita", cita["id"], medico["id"], f"{sucursal} {ini.isoformat()}")
    enviar_paciente(db, cfg, buzon, paciente, f"Cita agendada #{cita['id']}",
                    f"Su cita con {medico['nombre']} quedó agendada: {_fmt(ini, cfg)} en la sucursal {sucursal}. "
                    f"{cfg.recordatorio_horas:g} horas antes le pediremos confirmar su asistencia.", now)
    return "agendada"


# --------------------------------------------------------------------- confirmación del paciente
def procesar_confirmacion(db, cfg, buzon, correo, now):
    m = re.search(r"#?\b(\d+)\b", correo.asunto + " " + correo.cuerpo)
    cita = None
    if m:
        cita = db.execute("select c.* from citas c join pacientes p on p.id=c.paciente_id "
                          "where c.id=%s and p.email=%s", (int(m.group(1)), correo.remitente)).fetchone()
    if not cita:
        cita = db.execute("select c.* from citas c join pacientes p on p.id=c.paciente_id where p.email=%s "
                          "and c.estado='Agendada' and c.inicio > %s order by c.inicio limit 1",
                          (correo.remitente, now)).fetchone()
    if not cita or cita["estado"] != "Agendada":
        bitacora(db, now, "confirmacion_ignorada", detalle=f"{correo.remitente}: sin cita pendiente")
        return "sin_cita"
    db.execute("update citas set estado='Confirmada', confirmada_at=%s where id=%s", (now, cita["id"]))
    bitacora(db, now, "cita_confirmada", "cita", cita["id"], cita["medico_id"])
    p = db.execute("select * from pacientes where id=%s", (cita["paciente_id"],)).fetchone()
    enviar_paciente(db, cfg, buzon, p, f"Asistencia confirmada #{cita['id']}", "Gracias, su asistencia quedó confirmada.", now)
    return "confirmada"


# --------------------------------------------------------------------- recordatorio 24 h (RF-03)
def enviar_recordatorios(db, cfg, buzon, now):
    citas = db.execute(
        "select c.*, m.nombre as medico from citas c join medicos m on m.id=c.medico_id "
        "where c.estado in ('Agendada','Confirmada') and c.recordatorio_enviado_at is null "
        "and c.inicio > %s and c.inicio - make_interval(secs => %s) <= %s order by c.inicio",
        (now, cfg.recordatorio_horas * 3600, now)).fetchall()
    for c in citas:
        p = db.execute("select * from pacientes where id=%s", (c["paciente_id"],)).fetchone()
        try:
            enviar_paciente(db, cfg, buzon, p, f"Recordatorio de cita #{c['id']}",
                            f"Le recordamos su cita con {c['medico']}: {_fmt(c['inicio'], cfg)} en {c['sucursal']}. "
                            f"Responda CONFIRMO {c['id']} en las próximas {cfg.espera_confirmacion_min / 60:g} horas; "
                            "de lo contrario el lugar se ofrecerá a la lista de espera.", now)
        except Exception as exc:
            bitacora(db, now, "error_envio", "cita", c["id"], c["medico_id"], str(exc))
            continue
        db.execute("update citas set recordatorio_enviado_at=%s where id=%s", (now, c["id"]))
        bitacora(db, now, "recordatorio_enviado", "cita", c["id"], c["medico_id"])


# --------------------------------------------------------------------- lista de espera (RF-04)
def liberar_cita(db, cfg, buzon, cita, nuevo_estado, now):
    """Cancela la cita y ofrece automáticamente el lugar al primer candidato compatible."""
    db.execute("update citas set estado=%s where id=%s", (nuevo_estado, cita["id"]))
    bitacora(db, now, "cita_estado_cambiado", "cita", cita["id"], cita["medico_id"], nuevo_estado)
    cand = db.execute(
        "select * from lista_espera where not atendida and medico_id=%s and sucursal=%s order by creada_at, id limit 1",
        (cita["medico_id"], cita["sucursal"])).fetchone()
    if not cand:
        return None
    db.execute("update lista_espera set atendida=true where id=%s", (cand["id"],))
    nueva = db.execute(
        "insert into citas (paciente_id, medico_id, sucursal, inicio, fin, creada_at) values (%s,%s,%s,%s,%s,%s) returning *",
        (cand["paciente_id"], cita["medico_id"], cita["sucursal"], cita["inicio"], cita["fin"], now)).fetchone()
    p = db.execute("select * from pacientes where id=%s", (cand["paciente_id"],)).fetchone()
    med = db.execute("select nombre from medicos where id=%s", (cita["medico_id"],)).fetchone()
    bitacora(db, now, "cita_reasignada_lista_espera", "cita", nueva["id"], cita["medico_id"], f"desde cita {cita['id']}")
    enviar_paciente(db, cfg, buzon, p, f"Se liberó un lugar: cita #{nueva['id']}",
                    f"Se liberó un lugar con {med['nombre']}: {_fmt(nueva['inicio'], cfg)} en {nueva['sucursal']}. "
                    "Ya lo reservamos para usted; confirmaremos su asistencia 24 h antes.", now)
    return nueva


def liberar_sin_confirmar(db, cfg, buzon, now):
    vencidas = db.execute(
        "select * from citas where estado='Agendada' and confirmada_at is null and recordatorio_enviado_at is not null "
        "and recordatorio_enviado_at + make_interval(secs => %s) <= %s and inicio > %s order by inicio",
        (cfg.espera_confirmacion_min * 60, now, now)).fetchall()
    for c in vencidas:
        liberar_cita(db, cfg, buzon, c, "Cancelada por falta de confirmación", now)
