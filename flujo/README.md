# Flujo de la clínica (Misión 7)

Diagrama: [diagrama.md](diagrama.md). Versiones: [VERSIONES.md](VERSIONES.md). Todos los datos son ficticios.

## Puesta en marcha (una sola vez)

1. **Supabase:** crear un proyecto gratuito. En *SQL Editor* ejecutar `schema.sql`. Copiar la cadena de conexión **Session pooler** (los runners de GitHub usan IPv4).
2. **Cuenta de Gmail dedicada** (ficticia, solo para el proyecto): activar la verificación en dos pasos y crear una *contraseña de aplicación*. Activar IMAP.
3. **Secretos del repositorio** (*Settings → Secrets and variables → Actions*):
   `DATABASE_URL`, `MAIL_USER`, `MAIL_APP_PASSWORD`, `DIRECTORA_EMAIL`, `RECEPCION_EMAIL`.
4. **Cargar el catálogo** de médicos y horarios: ejecutar una vez `DATABASE_URL=... python -m clinica.seed` desde `flujo/`. Para cambiar horarios, editar `datos/*.csv` y repetir.
5. **Repositorio público** (así los minutos de Actions son gratis). Lanzar el workflow *Flujo clinica* con *Run workflow* y verificar el "ciclo ok" en el log. Desde ahí corre solo cada 15 min.

## Cómo se dispara cada proceso (para la prueba de aceptación)

Se escribe un correo al buzón de la clínica:

| Correo | Asunto | Cuerpo |
|---|---|---|
| Solicitud de cita | `SOLICITUD CITA` | `paciente:`, `correo:`, `medico:`, `sucursal:`, `fecha: AAAA-MM-DD`, `hora: HH:MM`; opcionales `folio:`, `seguro: sí`, `aseguradora:`, `lista_espera: sí` |
| Confirmación | `CONFIRMO 12` | (responder al recordatorio) |
| Resultado de laboratorio | cualquiera | PDF adjunto con `Paciente:`, `Folio:` y `Estudio:` |
| Autorización de aseguradora | `AUTORIZACION` | `folio_autorizacion:`, `paciente_folio:` y opcional `cita:` |
| Respuesta de pago | `PAGO DIRECTO 12` o `REAGENDAR 12` | (responder al aviso) |

## Pruebas

```bash
cd flujo && pip install -r requirements-dev.txt
TEST_DATABASE_URL=postgresql://usuario@host/clinica_test pytest -v
```

Las pruebas recrean el esquema `public` en la base indicada: usar una base de pruebas, nunca la de producción.

## Variables de ventana (para pruebas aceleradas)

`RECORDATORIO_HORAS` (24), `ESPERA_CONFIRMACION_MIN` (180), `SEGURO_HORAS` (48), `BUFFER_MIN` (10), `DURACION_CITA_MIN` (30).

## Limitaciones conocidas

* El cron de GitHub no garantiza puntualidad; ver riesgo R1 en `../5-riesgos.md`.
* El flujo con Gmail y Supabase reales no se ha ejecutado todavía; las pruebas usan un buzón simulado y PostgreSQL local.
* La extracción de PDF depende de los rótulos `Paciente`, `Folio` y `Estudio` (o sinónimos); lo que no se identifica va a `resultados_sin_asignar`.
