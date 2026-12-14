"""Pruebas de aceptación: cada prueba corresponde a un requisito del 2-alcance.md.
Fecha base: domingo 13/12/2026 12:00 (hora CDMX). Lunes = 14/12/2026."""
import psycopg
import pytest

from clinica.resultados import extraer_datos_pdf
from clinica.runner import ejecutar_ciclo
from conftest import correo, pdf_resultado, solicitud, t

AHORA = t(13, 12)


def n(db, sql, *p):
    return db.execute(sql, p).fetchone()["n"]


# ---------------------------------------------------------------- Proceso 1
def test_rf01_medico_sucursal_dia(db, cfg, buzon):
    # La Dra. López los lunes atiende en Centro, no en Norte
    solicitud(buzon, "Ana Prueba", "ana@example.invalid", "Dra. Ana López", "Norte", "2026-12-14", "10:00")
    ejecutar_ciclo(db, cfg, buzon, AHORA)
    assert n(db, "select count(*) n from citas") == 0
    msg = buzon.a("ana@example.invalid")[0]
    assert "Centro" in msg["cuerpo"]                       # propone la sucursal correcta
    assert "miércoles 16/12/2026 a las 09:00" in msg["cuerpo"]  # y el siguiente día hábil en Norte


def test_rf02_margen_10_minutos(db, cfg, buzon):
    for i, h in enumerate(["10:00", "10:30", "10:39", "10:40"]):
        solicitud(buzon, f"Pac {i}", f"p{i}@example.invalid", "Dra. Ana López", "Centro", "2026-12-14", h)
    ejecutar_ciclo(db, cfg, buzon, AHORA)
    horas = [r["h"] for r in db.execute(
        "select to_char(inicio at time zone 'America/Mexico_City','HH24:MI') h from citas order by inicio").fetchall()]
    assert horas == ["10:00", "10:40"]                       # 10:30 y 10:39 bloqueadas


def test_rf03_confirmacion_y_recordatorio_24h(db, cfg, buzon):
    solicitud(buzon, "Ana Prueba", "ana@example.invalid", "Dr. Luis Herrera", "Norte", "2026-12-15", "10:00")
    ejecutar_ciclo(db, cfg, buzon, AHORA)
    assert "Cita agendada" in buzon.a("ana@example.invalid")[0]["asunto"]       # confirmación al agendar
    ejecutar_ciclo(db, cfg, buzon, t(14, 9, 59))
    assert len(buzon.a("ana@example.invalid")) == 1                              # aún no
    ejecutar_ciclo(db, cfg, buzon, t(14, 10, 0))
    assert "Recordatorio" in buzon.a("ana@example.invalid")[1]["asunto"]       # exactamente 24 h antes
    ejecutar_ciclo(db, cfg, buzon, t(14, 10, 1))
    assert len(buzon.a("ana@example.invalid")) == 2                              # no se repite


def _escenario_espera(db, cfg, buzon):
    solicitud(buzon, "Ana Prueba", "ana@example.invalid", "Dr. Luis Herrera", "Norte", "2026-12-15", "10:00")
    solicitud(buzon, "Beto Prueba", "beto@example.invalid", "Dr. Luis Herrera", "Norte", "2026-12-15", "10:00", lista_espera="sí")
    solicitud(buzon, "Carla Prueba", "carla@example.invalid", "Dr. Luis Herrera", "Norte", "2026-12-15", "10:00", lista_espera="sí")
    ejecutar_ciclo(db, cfg, buzon, AHORA)


def test_rf04_lista_espera_tras_3h(db, cfg, buzon):
    _escenario_espera(db, cfg, buzon)
    ejecutar_ciclo(db, cfg, buzon, t(14, 10, 0))          # recordatorio
    ejecutar_ciclo(db, cfg, buzon, t(14, 12, 59))
    assert n(db, "select count(*) n from citas where estado='Agendada'") == 1   # sigue vigente
    ejecutar_ciclo(db, cfg, buzon, t(14, 13, 0))          # 3 h sin respuesta
    assert db.execute("select estado from citas where id=1").fetchone()["estado"] == "Cancelada por falta de confirmación"
    assert any("Se liberó un lugar" in m["asunto"] for m in buzon.a("beto@example.invalid"))   # primero en la fila
    assert not any("Se liberó" in m["asunto"] for m in buzon.a("carla@example.invalid"))


def test_rf04_si_confirma_no_se_libera(db, cfg, buzon):
    _escenario_espera(db, cfg, buzon)
    ejecutar_ciclo(db, cfg, buzon, t(14, 10, 0))
    correo(buzon, "ana@example.invalid", "Re: Recordatorio", "CONFIRMO 1")
    ejecutar_ciclo(db, cfg, buzon, t(14, 11, 0))
    ejecutar_ciclo(db, cfg, buzon, t(14, 13, 30))
    assert db.execute("select estado from citas where id=1").fetchone()["estado"] == "Confirmada"


# ---------------------------------------------------------------- Proceso 2
def test_rf05_extraccion_pdf():
    d = extraer_datos_pdf(pdf_resultado("Ana Prueba", "PX-1001", "Biometría hemática"))
    assert d == {"nombre": "Ana Prueba", "folio": "PX-1001", "estudio": "Biometría hemática"}


def _paciente_con_cita_lopez(db, cfg, buzon):
    solicitud(buzon, "Ana Prueba", "ana@example.invalid", "Dra. Ana López", "Centro", "2026-12-14", "10:00", folio="PX-1001")
    ejecutar_ciclo(db, cfg, buzon, t(13, 12))


def test_rf06_solo_medico_tratante(db, cfg, buzon):
    _paciente_con_cita_lopez(db, cfg, buzon)
    correo(buzon, "lab@example.invalid", "Resultados", "Adjunto", [("res.pdf", pdf_resultado("Ana Prueba", "PX-1001", "Perfil lipídico"))])
    ejecutar_ciclo(db, cfg, buzon, t(14, 9, 0))           # lunes, dentro del turno de la Dra. López
    destinos = {m["a"] for m in buzon.enviados if "Resultado de laboratorio" in m["asunto"]}
    assert destinos == {"dra.lopez@example.invalid"}      # nadie más recibe el resultado
    assert buzon.a("dra.lopez@example.invalid")[0]["adjuntos"][0][0] == "res.pdf"


def test_rnf01_acceso_por_rol(db, cfg, buzon):
    _paciente_con_cita_lopez(db, cfg, buzon)
    correo(buzon, "lab@example.invalid", "Resultados", "", [("res.pdf", pdf_resultado("Ana Prueba", "PX-1001", "Perfil lipídico"))])
    ejecutar_ciclo(db, cfg, buzon, t(14, 9, 0))
    # Recepción: permiso denegado
    db.execute("set role rol_recepcion")
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        db.execute("select * from resultados")
    db.execute("reset role")
    # Directora: tampoco lee el contenido clínico
    db.execute("set role rol_directora")
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        db.execute("select pdf from resultados")
    db.execute("reset role")
    # Médicos: cada uno ve solo lo suyo
    for medico, esperado in ((1, 1), (2, 0), (3, 0), (4, 0)):
        db.execute("set role rol_medico")
        db.execute("select set_config('app.medico_id', %s, false)", (str(medico),))
        assert db.execute("select count(*) n from resultados").fetchone()["n"] == esperado
        db.execute("reset role")


def test_rf10_notificacion_fuera_de_horario_se_encola(db, cfg, buzon):
    _paciente_con_cita_lopez(db, cfg, buzon)
    correo(buzon, "lab@example.invalid", "Resultados", "", [("res.pdf", pdf_resultado("Ana Prueba", "PX-1001", "Perfil lipídico"))])
    ejecutar_ciclo(db, cfg, buzon, t(14, 22, 0))          # lunes 22:00, fuera de turno
    notif = db.execute("select estado, liberar_en from notificaciones where destinatario_tipo='medico'").fetchone()
    assert notif["estado"] == "Encolado"
    assert notif["liberar_en"] == t(16, 9, 0)             # próximo turno de la Dra. López (miércoles 09:00)
    assert not any("Resultado" in m["asunto"] for m in buzon.a("dra.lopez@example.invalid"))
    ejecutar_ciclo(db, cfg, buzon, t(16, 8, 59))
    assert not any("Resultado" in m["asunto"] for m in buzon.a("dra.lopez@example.invalid"))
    ejecutar_ciclo(db, cfg, buzon, t(16, 9, 0))
    assert any("Resultado" in m["asunto"] for m in buzon.a("dra.lopez@example.invalid"))
    assert db.execute("select estado from notificaciones where destinatario_tipo='medico'").fetchone()["estado"] == "Enviado"


# ---------------------------------------------------------------- Proceso 3
def _cita_con_seguro(db, cfg, buzon, nombre, correo_pac, hora="10:00"):
    solicitud(buzon, nombre, correo_pac, "Dra. Marta Ruiz", "Centro", "2026-12-16", hora, seguro="sí", aseguradora="SegurosFicticios", folio=f"F-{nombre[:3]}")
    ejecutar_ciclo(db, cfg, buzon, AHORA)


def test_rf07_rf08_autorizacion_48h(db, cfg, buzon):
    _cita_con_seguro(db, cfg, buzon, "Sofia Prueba", "sofia@example.invalid")
    _cita_con_seguro(db, cfg, buzon, "Raul Prueba", "raul@example.invalid", "11:00")
    correo(buzon, "aseguradora@example.invalid", "AUTORIZACION", "folio_autorizacion: AUT-77\npaciente_folio: F-Rau")
    ejecutar_ciclo(db, cfg, buzon, t(14, 9, 59))          # 48 h menos 1 min: todavía no revisa
    assert db.execute("select count(*) n from citas where seguro_verificado_at is not null").fetchone()["n"] == 0
    ejecutar_ciclo(db, cfg, buzon, t(14, 10, 0))          # 48 h antes de la cita de Sofía (10:00)
    ejecutar_ciclo(db, cfg, buzon, t(14, 11, 0))          # 48 h antes de la cita de Raúl (11:00)
    estados = {r["email"]: r["estado_seguro"] for r in db.execute(
        "select p.email, c.estado_seguro from citas c join pacientes p on p.id=c.paciente_id").fetchall()}
    assert estados == {"sofia@example.invalid": "Pendiente de autorización", "raul@example.invalid": "Autorizada"}
    assert any("PAGO DIRECTO" in m["cuerpo"] for m in buzon.a("sofia@example.invalid"))   # RF-08
    assert not any("PAGO DIRECTO" in m["cuerpo"] for m in buzon.a("raul@example.invalid"))
    correo(buzon, "sofia@example.invalid", "PAGO DIRECTO 1")
    ejecutar_ciclo(db, cfg, buzon, t(14, 11, 0))
    assert db.execute("select estado_seguro from citas where id=1").fetchone()["estado_seguro"] == "Pago directo confirmado"


# ---------------------------------------------------------------- Transversales
def test_rf09_aviso_de_privacidad(db, cfg, buzon):
    solicitud(buzon, "Ana Prueba", "ana@example.invalid", "Dr. Luis Herrera", "Norte", "2026-12-15", "10:00")
    solicitud(buzon, "Beto Prueba", "beto@example.invalid", "Dr. Luis Herrera", "Norte", "2026-12-15", "10:00", lista_espera="sí")
    ejecutar_ciclo(db, cfg, buzon, AHORA)
    assert "AVISO DE PRIVACIDAD" in buzon.a("ana@example.invalid")[0]["cuerpo"]      # solicitud de cita
    assert "AVISO DE PRIVACIDAD" in buzon.a("beto@example.invalid")[0]["cuerpo"]     # lista de espera
    ejecutar_ciclo(db, cfg, buzon, t(14, 10, 0))
    assert "AVISO DE PRIVACIDAD" not in buzon.a("ana@example.invalid")[1]["cuerpo"]  # no se repite
    assert n(db, "select count(*) n from bitacora where evento='aviso_privacidad_enviado'") == 2   # acuse registrado


def test_rf11_bitacora_inmutable_y_consultable(db, cfg, buzon):
    _paciente_con_cita_lopez(db, cfg, buzon)
    correo(buzon, "lab@example.invalid", "Resultados", "", [("res.pdf", pdf_resultado("Ana Prueba", "PX-1001", "Perfil lipídico"))])
    ejecutar_ciclo(db, cfg, buzon, t(14, 9, 0))
    with pytest.raises(psycopg.errors.RaiseException):
        db.execute("update bitacora set evento='x'")
    with pytest.raises(psycopg.errors.RaiseException):
        db.execute("delete from bitacora")
    db.execute("set role rol_directora")
    filas = db.execute("select evento, medico_destinatario from v_bitacora_directora where evento='pdf_recibido' or evento='resultado_asignado'").fetchall()
    db.execute("reset role")
    assert {f["evento"] for f in filas} == {"pdf_recibido", "resultado_asignado"}
    assert any(f["medico_destinatario"] == "Dra. Ana López" for f in filas)


def test_rf12_reporte_semanal_lunes_8am(db, cfg, buzon):
    solicitud(buzon, "Ana Prueba", "ana@example.invalid", "Dr. Luis Herrera", "Centro", "2026-12-10", "10:00")
    solicitud(buzon, "Beto Prueba", "beto@example.invalid", "Dr. Luis Herrera", "Centro", "2026-12-10", "10:00", lista_espera="sí")
    ejecutar_ciclo(db, cfg, buzon, t(5, 12))              # sábado
    ejecutar_ciclo(db, cfg, buzon, t(9, 10, 0))           # miércoles: recordatorio
    ejecutar_ciclo(db, cfg, buzon, t(9, 13, 0))           # sin confirmar: libera y reasigna
    ejecutar_ciclo(db, cfg, buzon, t(14, 7, 59))          # lunes 7:59
    assert not any("Reporte semanal" in m["asunto"] for m in buzon.enviados)
    ejecutar_ciclo(db, cfg, buzon, t(14, 8, 0))           # lunes 8:00
    rep = [m for m in buzon.enviados if "Reporte semanal" in m["asunto"]]
    assert {m["a"] for m in rep} == {cfg.directora_email, cfg.recepcion_email}
    assert "reasignados desde lista de espera: 1" in rep[0]["cuerpo"]
    ejecutar_ciclo(db, cfg, buzon, t(14, 9, 0))
    assert len([m for m in buzon.enviados if "Reporte semanal" in m["asunto"]]) == 2   # una sola vez


# ---------------------------------------------------------------- Errores y encadenamiento
def test_errores_pdf_ilegible_y_paciente_desconocido(db, cfg, buzon):
    correo(buzon, "lab@example.invalid", "Resultados", "", [("roto.pdf", b"esto no es un pdf")])
    correo(buzon, "lab@example.invalid", "Resultados", "", [("x.pdf", pdf_resultado("Persona Inexistente", "ZZ-0", "Orina"))])
    ejecutar_ciclo(db, cfg, buzon, t(14, 9, 0))                      # no debe lanzar excepción
    assert n(db, "select count(*) n from resultados_sin_asignar") == 2
    assert n(db, "select count(*) n from resultados") == 0
    avisos = [m for m in buzon.a(cfg.directora_email) if "sin asignar" in m["asunto"]]
    assert len(avisos) == 2 and all("Orina" not in a["cuerpo"] for a in avisos)   # sin contenido clínico


def test_correo_repetido_se_procesa_una_vez(db, cfg, buzon):
    solicitud(buzon, "Ana Prueba", "ana@example.invalid", "Dr. Luis Herrera", "Norte", "2026-12-15", "10:00")
    buzon.entrada.append(buzon.entrada[0])
    ejecutar_ciclo(db, cfg, buzon, AHORA)
    assert n(db, "select count(*) n from citas") == 1


def test_smtp_caido_se_reintenta(db, cfg, buzon):
    solicitud(buzon, "Ana Prueba", "ana@example.invalid", "Dr. Luis Herrera", "Norte", "2026-12-15", "10:00")
    ejecutar_ciclo(db, cfg, buzon, AHORA)
    buzon.fallar_a.add("ana@example.invalid")
    ejecutar_ciclo(db, cfg, buzon, t(14, 10, 0))                     # falla el envío del recordatorio
    assert n(db, "select count(*) n from bitacora where evento='error_envio'") == 1
    buzon.fallar_a.clear()
    ejecutar_ciclo(db, cfg, buzon, t(14, 10, 1))                     # reintento exitoso
    assert any("Recordatorio" in m["asunto"] for m in buzon.a("ana@example.invalid"))


def test_cadena_completa_3_procesos(db, cfg, buzon):
    """Cita -> lista de espera libera lugar -> seguro del reasignado -> resultado al médico."""
    solicitud(buzon, "Ana Prueba", "ana@example.invalid", "Dra. Marta Ruiz", "Centro", "2026-12-16", "10:00")
    solicitud(buzon, "Beto Prueba", "beto@example.invalid", "Dra. Marta Ruiz", "Centro", "2026-12-16", "10:00",
              lista_espera="sí", seguro="sí", aseguradora="SegurosFicticios", folio="PX-2002")
    ejecutar_ciclo(db, cfg, buzon, AHORA)
    ejecutar_ciclo(db, cfg, buzon, t(15, 10, 0))                     # recordatorio a Ana
    ejecutar_ciclo(db, cfg, buzon, t(15, 13, 0))                     # Ana no confirma: lugar para Beto
    assert n(db, "select count(*) n from citas where paciente_id=2 and estado='Agendada'") == 1
    ejecutar_ciclo(db, cfg, buzon, t(15, 13, 1))                     # 48 h ya pasaron: se valida el seguro de Beto
    assert any("PAGO DIRECTO" in m["cuerpo"] for m in buzon.a("beto@example.invalid"))
    correo(buzon, "lab@example.invalid", "Resultados", "", [("b.pdf", pdf_resultado("Beto Prueba", "PX-2002", "Glucosa"))])
    ejecutar_ciclo(db, cfg, buzon, t(16, 8, 30))                     # miércoles dentro del turno de la Dra. Ruiz
    assert {m["a"] for m in buzon.enviados if "Resultado de laboratorio" in m["asunto"]} == {"dra.ruiz@example.invalid"}
