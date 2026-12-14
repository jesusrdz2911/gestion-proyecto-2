# Misión 5: Registro de Riesgos

* **Consultor responsable:** Jesus Alejandro Rodriguez Ramirez (`jesusrdz2911`)
* Escala: probabilidad (P) e impacto (I) del 1 al 5. Exposición = P × I. Ordenado de mayor a menor.

## 1. Registro (11 riesgos propios del proyecto)

| ID | Tipo | Riesgo | P | I | P × I | Señal de alerta | Respuesta | Responsable |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| R1 | Proveedor | El cron de GitHub Actions se retrasa u omite ejecuciones justo durante la prueba de aceptación, y el flujo no reacciona a tiempo | 4 | 5 | **20** | Más de 5 min sin "ciclo ok" en el log de Actions; ejecuciones en cola | **Mitigar** | Consultor |
| R2 | Calendario | Una sola persona con 42 h de esfuerzo y fecha límite (7-dic) vencida o muy ajustada: entrega incompleta | 4 | 4 | **16** | SPI < 0.90 en cualquier revisión; paquetes de la ruta crítica sin iniciar | **Mitigar** | Consultor |
| R3 | Datos | Los PDF del laboratorio traen un formato distinto al esperado (otro rótulo de nombre/folio) y no se identifica al paciente | 3 | 5 | **15** | Aumento de registros en `resultados_sin_asignar` | **Mitigar** | Consultor |
| R4 | Proveedor | Supabase Free pausa el proyecto (1 semana sin actividad) o llega a su límite de 500 MB | 3 | 5 | **15** | Errores de conexión a la BD en el log; aviso de pausa del proveedor | **Transferir** | Consultor |
| R5 | Proveedor | Gmail bloquea el inicio de sesión IMAP/SMTP o se alcanza el límite de 500 correos/día | 3 | 4 | **12** | Error de autenticación o de envío (`error_envio` en bitácora) | **Mitigar** | Consultor |
| R6 | Proveedor | GitHub desactiva los workflows programados tras 60 días sin actividad en el repositorio | 2 | 5 | **10** | La pestaña Actions muestra el workflow deshabilitado; no hay ejecuciones nuevas | **Evitar** | Consultor |
| R7 | Interesados | Un cambio de permisos expone resultados clínicos a Recepción u otro médico (Directora) | 2 | 5 | **10** | La prueba `test_rnf01_acceso_por_rol` falla | **Evitar** | Consultor |
| R8 | Datos | Dos pacientes con el mismo nombre: el resultado se asigna al equivocado | 2 | 5 | **10** | Resultados con nombre ambiguo sin folio | **Evitar** | Consultor |
| R9 | Datos | Credenciales publicadas por error en el repositorio público | 2 | 5 | **10** | La prueba `test_rnf04_sin_credenciales_en_texto_plano` falla | **Evitar** | Consultor |
| R10 | Interesados | Recepción o los médicos piden cambiar las reglas (margen de 10 min, horarios) a mitad del proyecto | 3 | 3 | **9** | Solicitudes informales de cambio | **Mitigar** | Consultor |
| R11 | Técnico | Error de zona horaria que envía avisos a médicos fuera de su horario | 2 | 3 | **6** | Notificaciones `Enviado` con hora fuera del turno | **Evitar** | Consultor |

## 2. Respuestas detalladas a los 4 riesgos más altos

| ID | Estrategia | Qué se hace concretamente | Señal que lo avisa | Responsable |
| :--- | :--- | :--- | :--- | :--- |
| R1 | Mitigar | Cada ejecución de 15 min corre ciclos internos cada 60 s durante unos 14 min, con `concurrency` para que no se pisen. Así un retraso del cron no deja huecos largos. Plan B: lanzar el workflow a mano (`workflow_dispatch`) desde la app de GitHub al iniciar la prueba | Más de 5 min sin "ciclo ok" | Consultor |
| R2 | Mitigar | Trabajar primero la ruta crítica, con pruebas automáticas que reducen el retrabajo. Entregar lo evaluable (flujo y documentos) y registrar lo pendiente en el acta de aceptación | SPI < 0.90 | Consultor |
| R3 | Mitigar | Las expresiones regulares aceptan varios rótulos (Paciente/Nombre, Folio/ID/Expediente, Estudio/Prueba). Si no identifican al paciente, el PDF queda en `resultados_sin_asignar` y se avisa a la Directora (solo metadatos), así que no se pierde | `resultados_sin_asignar` crece | Consultor |
| R4 | Transferir | El flujo corre cada 60 s y mantiene el proyecto activo. Si aun así se pausa o se llena, se contrata Supabase Pro por $25 USD ($498.06 MXN/mes), dentro del techo de $800 | Error de conexión | Consultor |

## 3. Riesgo activado por el docente

> Registrar aquí lo que pasó realmente cuando el docente activó uno de los riesgos. Si no se activó ninguno antes de la entrega, borrar la tabla y escribir: *"Al momento de la entrega el docente no activó ningún riesgo del registro."*

| Campo | Registro |
| :--- | :--- |
| Riesgo activado (ID) | *[completar]* |
| Fecha y hora | *[completar]* |
| Qué pasó | *[completar]* |
| Respuesta aplicada | *[completar]* |
| Horas que costó | *[completar] h → [completar] × $89.01 = $[completar] MXN* |
| Resultado | *[completar]* |
