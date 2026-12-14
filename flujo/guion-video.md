# Guion del video (3 minutos, sin tocar nada)

Antes de grabar: workflow en marcha, buzón de la clínica a la vista, una pantalla con la tabla `v_bitacora_directora` de Supabase y la bandeja de entrada de las cuentas de prueba.

| Tiempo | Qué se muestra | Qué se dice |
|---|---|---|
| 0:00 a 0:20 | README y diagrama del flujo | "Tres procesos encadenados que corren solos en GitHub Actions con la computadora cerrada." |
| 0:20 a 1:05 | **Proceso 1.** Enviar `SOLICITUD CITA` válida, una a sucursal incorrecta y una pegada a otra cita | Llega la confirmación con Aviso de Privacidad; la incorrecta propone otra sucursal; la pegada queda bloqueada por el margen de 10 min. Mostrar la lista de espera y la liberación a las 3 h con ventana acelerada |
| 1:05 a 1:50 | **Proceso 2.** Enviar un correo con PDF fuera del horario del médico y otro dentro | Fuera de turno: `Encolado` y sale al abrir turno; dentro de turno: llega solo al médico tratante. Mostrar a Recepción con "permiso denegado" |
| 1:50 a 2:35 | **Proceso 3.** Cita con seguro a menos de 48 h, con y sin folio | Una queda `Autorizada`; la otra recibe el aviso de pago directo. Responder `PAGO DIRECTO` |
| 2:35 a 3:00 | Bitácora de la Directora y reporte semanal | "Cada evento queda en una bitácora inmutable. Costo de operación: $0 al mes, techo $800." |

Se trata de **mostrar lo que recibe cada interesado**: Directora (bitácora), Médicos (aviso en turno) y Recepción (agenda y reporte).
