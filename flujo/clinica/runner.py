"""Orquestador: un ciclo lee el correo, ejecuta los 3 procesos encadenados y entrega avisos.

Uso en la nube (GitHub Actions):  python -m clinica.runner --duracion-min 14 --intervalo-seg 60
"""
import argparse
import os
import sys
import time
from datetime import datetime, timezone

from . import citas, resultados, seguros
from .config import Config
from .db import bitacora, conectar, norm
from .notif import liberar_cola
from .reportes import reporte_semanal


def clasificar(correo) -> str:
    asunto = norm(correo.asunto)
    if correo.adjuntos:
        return "resultado"
    if asunto.startswith("solicitud cita") or asunto.startswith("solicitud de cita"):
        return "solicitud"
    if asunto.startswith("autorizacion"):
        return "autorizacion"
    if "pago directo" in asunto or "reagendar" in asunto or "pago directo" in norm(correo.cuerpo)[:80] or "reagendar" in norm(correo.cuerpo)[:80]:
        return "pago"
    if "confirmo" in asunto or "confirmo" in norm(correo.cuerpo)[:80]:
        return "confirmacion"
    return "ignorado"


MANEJADORES = {
    "solicitud": citas.procesar_solicitud,
    "confirmacion": citas.procesar_confirmacion,
    "resultado": resultados.procesar_resultado,
    "autorizacion": seguros.procesar_autorizacion,
    "pago": seguros.procesar_respuesta_pago,
}


def _seguro(db, now, nombre, fn, *args):
    """Un error en un paso no detiene el ciclo: queda en bitácora y se reintenta (RF: manejo de errores)."""
    try:
        return fn(*args)
    except Exception as exc:
        bitacora(db, now, "error", nombre, detalle=f"{type(exc).__name__}: {exc}")
        return None


def ejecutar_ciclo(db, cfg, buzon, now=None):
    now = now or datetime.now(timezone.utc)
    # 1) ENTRADAS: correos nuevos (solicitudes, confirmaciones, PDFs, autorizaciones)
    for correo in _seguro(db, now, "leer_buzon", buzon.fetch_nuevos) or []:
        ya = db.execute("select 1 from correos_procesados where message_id=%s", (correo.message_id,)).fetchone()
        if ya:
            buzon.marcar_leido(correo)
            continue
        tipo = clasificar(correo)
        manejador = MANEJADORES.get(tipo)
        if manejador:
            _seguro(db, now, f"correo_{tipo}", manejador, db, cfg, buzon, correo, now)
        else:
            bitacora(db, now, "correo_ignorado", detalle=correo.asunto[:80])
        db.execute("insert into correos_procesados (message_id, procesado_en) values (%s,%s) on conflict do nothing",
                   (correo.message_id, now))
        buzon.marcar_leido(correo)
    # 2) PROCESO 1 (tiempos) -> 3) PROCESO 3 (consume las citas del 1) -> 4) cola de médicos
    _seguro(db, now, "recordatorios", citas.enviar_recordatorios, db, cfg, buzon, now)
    _seguro(db, now, "lista_espera", citas.liberar_sin_confirmar, db, cfg, buzon, now)
    _seguro(db, now, "seguros", seguros.verificar_autorizaciones, db, cfg, buzon, now)
    _seguro(db, now, "cola_medicos", liberar_cola, db, cfg, buzon, now)
    _seguro(db, now, "reporte_semanal", reporte_semanal, db, cfg, buzon, now)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--duracion-min", type=float, default=0, help="0 = un solo ciclo")
    ap.add_argument("--intervalo-seg", type=float, default=60)
    args = ap.parse_args()

    from .mail import BuzonReal
    cfg, buzon = Config.desde_entorno(), BuzonReal()
    db = conectar(os.environ["DATABASE_URL"])
    fin = time.monotonic() + args.duracion_min * 60
    while True:
        ejecutar_ciclo(db, cfg, buzon)
        print(f"ciclo ok {datetime.now(timezone.utc).isoformat()}", flush=True)
        if time.monotonic() + args.intervalo_seg >= fin:
            break
        time.sleep(args.intervalo_seg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
