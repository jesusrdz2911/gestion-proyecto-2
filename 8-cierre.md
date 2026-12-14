# Misión 8: Calidad y Cierre

* **Consultor responsable:** Jesus Alejandro Rodriguez Ramirez (`jesusrdz2911`)
* **Entorno de las pruebas:** suite automática (`pytest`, 19 pruebas) sobre PostgreSQL 16.15 con un buzón simulado, con datos ficticios. Se ejecuta con `cd flujo && pytest`.

> **Verificación en la nube (RNF-02):** el workflow de GitHub Actions ya se ejecutó en la nube con los secretos cargados. La ejecución [#49204207567](https://github.com/jesusrdz2911/gestion-proyecto-2/actions/runs/49204207567) terminó con éxito en 13 min 36 s y registró un `ciclo ok` cada ≈ 60 s (13-dic-2026, hora del centro de México). Falta anotar abajo el resultado de la prueba de punta a punta con un correo real y la computadora apagada.

| Prueba de punta a punta en la nube | Registro |
| :--- | :--- |
| Correo enviado (asunto y hora) | *[completar]* |
| Respuesta recibida (hora) | *[completar]* |
| Computadora apagada durante la prueba | *[completar: sí / no]* |
| Resultado | *[completar: pasa / no pasa]* |

## 1. Pruebas de requisitos

| Prueba | Requisito | Datos de entrada | Esperado | Obtenido | Pasa |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `test_rf01_medico_sucursal_dia` | RF-01 | Dra. López, sucursal Norte, lunes 14/12 10:00 | Rechaza; propone Centro y el siguiente día hábil en Norte | Sin cita creada; el correo menciona Centro y "miércoles 16/12/2026 09:00" | ✅ |
| `test_rf02_margen_10_minutos` | RF-02 | Solicitudes a las 10:00, 10:30, 10:39 y 10:40 | Solo quedan 10:00 y 10:40 | Citas: 10:00 y 10:40 | ✅ |
| `test_rf03_confirmacion_y_recordatorio_24h` | RF-03 | Cita martes 10:00; ciclos a 09:59, 10:00 y 10:01 del lunes | Confirmación al agendar; recordatorio a las 10:00 exactas; sin repetir | Correcto | ✅ |
| `test_rf04_lista_espera_tras_3h` | RF-04 | Ana sin confirmar; Beto y Carla en lista; ciclos a +2:59 y +3:00 | A las 3:00 pasa a `Cancelada por falta de confirmación`; se avisa solo a Beto | Correcto | ✅ |
| `test_rf04_si_confirma_no_se_libera` | RF-04 | Ana responde CONFIRMO | La cita sigue `Confirmada` | Correcto | ✅ |
| `test_rf05_extraccion_pdf` | RF-05 | PDF con Paciente, Folio y Estudio | Extrae los tres datos en formato estructurado | `{nombre, folio, estudio}` correctos | ✅ |
| `test_rf06_solo_medico_tratante` | RF-06 | PDF de Ana con próxima cita con la Dra. López | Solo la Dra. López recibe el aviso con el PDF | Único destinatario: `dra.lopez@…` | ✅ |
| `test_rnf01_acceso_por_rol` | RNF-01 | Lectura de `resultados` con rol Recepción, Directora y cada médico | Recepción y Directora: permiso denegado; cada médico ve solo lo suyo (1, 0, 0, 0) | `InsufficientPrivilege` y conteos 1, 0, 0, 0 | ✅ |
| `test_rf07_rf08_autorizacion_48h` | RF-07, RF-08 | Dos citas con seguro; una con folio de autorización | A las 48 h: una `Autorizada` y otra `Pendiente de autorización` con aviso de PAGO DIRECTO o REAGENDAR | Correcto; a 47 h 59 min no verifica | ✅ |
| `test_rf09_aviso_de_privacidad` | RF-09 | Solicitud de cita y registro en lista de espera de pacientes nuevos | El primer mensaje lleva el Aviso con acuse; el segundo ya no | 2 acuses en bitácora | ✅ |
| `test_rf10_notificacion_fuera_de_horario_se_encola` | RF-10 | Resultado el lunes 22:00 | `Encolado`; sale el miércoles a las 09:00 exactas (próximo turno) | `Encolado` y liberado a las 09:00; a las 08:59 no sale | ✅ |
| `test_rf11_bitacora_inmutable_y_consultable` | RF-11 | UPDATE/DELETE sobre la bitácora; consulta con rol Directora | Se rechazan; la vista muestra fecha, evento y médico | Error del trigger y vista correcta | ✅ |
| `test_rf12_reporte_semanal_lunes_8am` | RF-12 | Cancelación y reasignación en la semana | Nada a las 07:59; a las 08:00 llega a Directora y Recepción; una sola vez | Correcto: "reasignados desde lista de espera: 1" | ✅ |
| RF-13 | RF-13 | n/a | Excluido (sin páginas web) | No existe interfaz HTML | ✅ n/a |
| `test_rnf03_costo_mensual_dentro_del_techo` | RNF-03 | `costos.json` | ≤ $800.00 MXN | $0.00 (contingencia $498.06) | ✅ |
| `test_rnf04_sin_credenciales_en_texto_plano` | RNF-04 | Escaneo de todo el repositorio | Sin contraseñas, tokens ni URLs con clave | Sin hallazgos | ✅ |
| RNF-02 (nube autónoma) | RNF-02 | Disparo real con la computadora apagada | Los 3 procesos corren solos | Workflow en la nube con ciclos `ok` cada ≈ 60 s; falta la prueba con correo real (ver tabla de arriba) | 🟡 parcial |
| `test_errores_pdf_ilegible_y_paciente_desconocido` | Manejo de errores | PDF corrupto y paciente inexistente | No truena; van a "sin asignar"; la Directora recibe solo metadatos | Correcto | ✅ |
| `test_correo_repetido_se_procesa_una_vez` | Robustez | Mismo correo dos veces | Una sola cita | 1 cita | ✅ |
| `test_smtp_caido_se_reintenta` | Robustez | SMTP caído en el recordatorio | Error en bitácora y reintento exitoso | Correcto | ✅ |
| `test_cadena_completa_3_procesos` | Encadenamiento | Ana no confirma; Beto (con seguro) toma el lugar; llega su PDF | El seguro de Beto se valida y el PDF va solo a la Dra. Ruiz | Correcto | ✅ |

**Resultado: 19 de 19 pruebas automáticas pasan.** RNF-02 está verificado de forma parcial (el workflow corre en la nube); falta registrar la prueba con correo real.

## 2. Indicadores antes y después

| Indicador | Antes (manual) | Después (automatizado) | Tipo de dato |
| :--- | :--- | :--- | :--- |
| **Tiempo por operación** | ≈ 6 min por cita (agendar, recordar y confirmar) | 20 solicitudes procesadas en 0.07 s (≈ 4 ms c/u); 5 PDF en 0.03 s. Latencia máxima ≈ 60 s por el ciclo | Antes: supuesto del consultor. Después: **medido** |
| **Errores** | Citas empalmadas y resultados mal dirigidos posibles | 0 choques de margen y 0 resultados mal asignados en las pruebas | Antes: no medido. Después: **medido** en pruebas |
| **Directora médica:** resultados vistos solo por el médico tratante | Sin control por rol | 100 % (RLS y permisos; Recepción: denegado) | **Medido** |
| **Médicos:** avisos fuera de horario | Posibles | 0 (se encolan hasta el turno) | **Medido** |
| **Recepción:** tiempo para reasignar un lugar | Depende de que alguien llame | ≤ 1 ciclo (≈ 60 s), contra el objetivo de menos de 15 min | **Medido** en simulación |
| **Costo mensual real de operar** | n/a | **$0.00 MXN** (contingencia $498.06) contra el techo de $800.00 | Fuentes en `3-cronograma.md` |

## 3. Retorno de la inversión

Supuestos del consultor (no son datos del cliente; ajustar con los reales): 4 médicos × 7 consultas/día × 22 días = **616 citas/mes**. Se asume 20 % con seguro (123/mes) y 150 resultados/mes. Tiempo manual: 6 min por cita, 5 min por validación de seguro y 4 min por resultado. El sistema evita el **70 %** de ese trabajo. Tarifa de Recepción: **$59.77/h** ([Jooble México, recepción, dato del 9-dic-2026](https://mx.jooble.org/salary/recepcion)).

| Concepto | Cálculo | Valor |
| :--- | :--- | ---: |
| Horas manuales al mes | (616×6 + 123×5 + 150×4) / 60 | 81.85 h |
| Horas ahorradas al mes (70 %) | 81.85 × 0.70 | 57.29 h |
| **Ahorro mensual** | 57.29 × $59.77 | **$3,424.52** |
| **Ahorro de 1 año** | × 12 | **$41,094.27** |
| Costo de construir (con reserva de 10 %) | 42 h × $89.01 × 1.10 | $4,112.26 |
| Costo de operar 1 año (plan elegido) | 12 × $0.00 | $0.00 |
| **Costo total año 1** | | **$4,112.26** |
| **ROI año 1** | (41,094.27 − 4,112.26) / 4,112.26 | **≈ 899 %** |
| **Recuperación de la inversión** | 4,112.26 / 3,424.52 | **≈ 1.2 meses** |
| *Peor caso (Supabase Pro todo el año)* | Costo año 1 = 4,112.26 + 12 × 498.06 = $10,088.98 | ROI ≈ 307 %; recuperación ≈ 1.4 meses |

El ROI es alto porque el costo de operación es casi nulo y el ahorro se mide en horas de Recepción. Depende por completo de los supuestos de volumen y tiempo manual. Si el cliente confirma cifras menores, el resultado baja, pero el costo de construcción es pequeño.

## 4. Lecciones aprendidas

* **Qué estimé mal:** el Gantt asignaba un día completo a cada paquete y terminaba el 8-dic, un día después de la fecha límite del 7-dic. Debí revisar el calendario contra la fecha de entrega al planear. Además, el esfuerzo real (≈ 48 h, estimadas al cierre y por ajustar con las horas reales de los issues, contra 42 h planeadas) rebasó el PERT en el trabajo de pruebas y de la base de datos.
* **Qué riesgo no vi venir:** que el cron de GitHub Actions no garantiza puntualidad y que desactiva los workflows tras 60 días sin actividad. Lo descubrí al investigar los límites de la herramienta (Misión 4). Lo debí poner desde el principio como el riesgo principal.
* **Qué haría distinto:** (1) probar el disparador en la nube desde la primera revisión y no al final; (2) llevar horas reales en cada issue desde el inicio, porque el valor ganado exige datos; (3) pedir al cliente un PDF de ejemplo real de cada laboratorio antes de diseñar la extracción; (4) cerrar el calendario con holgura antes de la fecha límite.
* **Qué salió bien:** poner la seguridad de los roles en la base de datos y no en el código; probar cada requisito con su criterio "se cumple si…" desde el diseño.

## 5. Acta de aceptación

**Proyecto:** Automatización de citas, resultados de laboratorio y autorizaciones de aseguradoras.
**Cliente:** Clínica de Especialidades. **Consultora:** Soluciones de Automatización Clínica (SAC). **Consultor:** Jesus Alejandro Rodriguez Ramirez.

| Entregado | Pendiente |
| :--- | :--- |
| Acta, alcance, cronograma, herramientas, riesgos y control (Misiones 1 a 6) | Prueba de punta a punta de RNF-02 con un correo real y la computadora apagada (el workflow ya corre en la nube) |
| Flujo de los 3 procesos en `/flujo` con esquema de BD, roles y workflow de GitHub Actions | Video de 3 minutos (guion en `flujo/guion-video.md`) |
| 19 pruebas automáticas en verde | Registro del riesgo activado por el docente y de la solicitud de cambio real |
| Presupuesto de construcción ($4,112.26) y de operación ($0.00; contingencia $498.06) | Valores reales de horas por issue para el valor ganado |

**Criterios cumplidos:** RF-01 a RF-12, RNF-01, RNF-03, RNF-04 (por pruebas automáticas). **Verificado parcialmente:** RNF-02 (workflow en la nube funcionando; falta la prueba con correo real).

| | |
| :--- | :--- |
| **Firma del cliente (docente):** ________________________ | **Fecha:** ____ / ____ / 2026 |
| **Firma del consultor:** ________________________ | **Fecha:** ____ / ____ / 2026 |
