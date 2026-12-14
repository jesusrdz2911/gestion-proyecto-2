"""RF-12: reporte semanal (lunes 8:00) a Directora y Recepción."""
from datetime import timedelta

from .db import bitacora
from .notif import enviar_interno


def reporte_semanal(db, cfg, buzon, now):
    local = now.astimezone(cfg.tz)
    if local.weekday() != 0 or local.hour < 8:
        return False
    semana = f"{local.isocalendar().year}-W{local.isocalendar().week:02d}"
    if db.execute("select 1 from bitacora where evento='reporte_semanal' and detalle=%s", (semana,)).fetchone():
        return False
    desde = now - timedelta(days=7)

    def cuenta(evento):
        return db.execute("select count(*) n from bitacora where evento=%s and ts >= %s and ts < %s",
                          (evento, desde, now)).fetchone()["n"]

    canceladas = db.execute(
        "select count(*) n from bitacora where evento='cita_estado_cambiado' and detalle like 'Cancelada por falta%%' "
        "and ts >= %s and ts < %s", (desde, now)).fetchone()["n"]
    reasignadas, pago = cuenta("cita_reasignada_lista_espera"), cuenta("pago_directo_confirmado")
    pct = f"{100 * reasignadas / canceladas:.0f}%" if canceladas else "n/a"
    cuerpo = (f"Reporte semanal {semana}\n- Citas liberadas por falta de confirmación: {canceladas}\n"
              f"- Espacios reasignados desde lista de espera: {reasignadas} ({pct} recuperado)\n"
              f"- Citas con seguro salvadas por pago directo: {pago}\n"
              f"- Autorizaciones gestionadas: {cuenta('autorizacion_recibida') + cuenta('seguro_autorizada')}")
    for tipo, email in (("directora", cfg.directora_email), ("recepcion", cfg.recepcion_email)):
        enviar_interno(db, cfg, buzon, tipo, email, f"Reporte semanal de ocupación {semana}", cuerpo, now)
    bitacora(db, now, "reporte_semanal", detalle=semana)
    return True
