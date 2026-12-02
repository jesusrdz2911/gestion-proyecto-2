# Misión 2: Alcance del Proyecto, Requisitos y EDT

* **Consultor responsable:** Jesus Alejandro Rodriguez Ramirez (`jesusrdz2911`)
* **Modalidad de ejecución:** Consultoría individual

## 1. Requisitos Funcionales (Priorización MoSCoW)

| ID | Requisito Funcional | Prioridad (MoSCoW) | Se cumple si… | Paquete EDT |
| :--- | :--- | :--- | :--- | :--- |
| **RF-01** | **Validación de médico y sucursal por día:** El sistema debe asignar citas validando que el médico solicitado atienda en la sucursal elegida el día de la semana correspondiente. *(Restricción)* | **Debe** | Al ingresar una solicitud para un médico en una sucursal donde no labora ese día, el flujo rechaza el agendamiento y propone el siguiente día hábil en esa sucursal o la sucursal correcta. | 2.1 |
| **RF-02** | **Bloqueo de 10 minutos entre consultas:** El sistema debe reservar automáticamente un margen libre de 10 minutos después de cada cita agendada para el médico. *(Restricción / Interesado)* | **Debe** | Al intentar agendar dos citas consecutivas (ej. 10:00–10:30 y 10:30–11:00), el sistema bloquea el inicio de la segunda hasta las 10:40 como mínimo. | 2.1 |
| **RF-03** | **Confirmación y recordatorio 24 h antes:** El flujo debe enviar un mensaje de confirmación al agendar y un recordatorio automático exactamente 24 horas antes de la consulta. | **Debe** | El registro de ejecuciones muestra el envío automático del recordatorio 24 h antes de la hora programada de la cita sin intervención manual. | 2.2 |
| **RF-04** | **Liberación a lista de espera tras 3 h:** Si el paciente no confirma su asistencia dentro de las 3 horas posteriores al recordatorio, el sistema libera el espacio y lo ofrece automáticamente al siguiente paciente en lista de espera. | **Debe** | Al simular falta de respuesta tras 3 horas (o ventana de prueba acelerada), el estado de la cita pasa a `Cancelada por falta de confirmación` y se envía notificación al primer candidato compatible de la lista de espera. | 2.2 |
| **RF-05** | **Recepción y extracción de PDFs de laboratorio:** El flujo debe detectar correos entrantes de laboratorios con archivos PDF adjuntos y extraer el identificador del paciente y el tipo de estudio. | **Debe** | Al enviar un correo con un PDF de prueba, el sistema extrae correctamente el nombre/ID del paciente en formato estructurado sin intervención humana. | 3.1 |
| **RF-06** | **Asociación y alerta exclusiva al médico tratante:** Cada resultado procesado debe vincularse al expediente del paciente y enviarse únicamente al médico tratante antes de su siguiente cita programada. *(Restricción)* | **Debe** | El médico asignado a la próxima cita del paciente recibe la notificación del resultado, mientras que el usuario de Recepción y los otros 3 médicos tienen denegado el acceso al archivo. | 3.2 |
| **RF-07** | **Validación de autorización de aseguradora 48 h antes:** Para pacientes con seguro médico, el sistema debe verificar si existe folio de autorización previa 48 horas antes de la consulta. | **Debe** | Al llegar a la marca de 48 h previas a una cita con seguro registrado, el flujo consulta el estatus de autorización en la base de datos y clasifica la cita como `Autorizada` o `Pendiente de autorización`. | 4.1 |
| **RF-08** | **Notificación de pago directo por falta de autorización:** Si a las 48 h previas no existe autorización de la aseguradora, el sistema debe avisar automáticamente al paciente para que confirme si cubrirá la consulta mediante pago directo. | **Debe** | Cuando una cita con seguro llega a las 48 h sin folio de autorización, se dispara un mensaje automático al paciente con las opciones de confirmar pago directo o reagendar. | 4.2 |
| **RF-09** | **Envío obligatorio de Aviso de Privacidad:** Toda primera interacción con un paciente (solicitud de cita o registro en lista de espera) debe incluir el Aviso de Privacidad conforme a la LFPDPPP. *(Restricción)* | **Debe** | El payload de salida del primer mensaje enviado a cualquier paciente nuevo contiene el texto/enlace del Aviso de Privacidad y registra el acuse de envío. | 1.3 |
| **RF-10** | **Restricción de horario para notificaciones a médicos:** El sistema debe encolar cualquier aviso dirigido a un médico que se genere fuera de su horario laboral y entregarlo al inicio de su siguiente turno. *(Interesado)* | **Debe** | Si llega un resultado de laboratorio a las 22:00 h, el registro de notificaciones muestra estado `Encolado` y se libera exactamente a la hora de entrada del médico al día siguiente. | 3.2 |
| **RF-11** | **Bitácora de auditoría para Directora Médica:** El sistema debe registrar en un log inmutable cada recepción de PDF, cambio de estado de cita y acceso a resultados clínicos. | **Debería** | La Directora Médica puede consultar una tabla o reporte consolidado con fecha, hora, evento y médico destinatario de todos los estudios recibidos. | 3.2 |
| **RF-12** | **Reporte semanal de ocupación y pérdidas evitadas:** Envío automático cada lunes a las 8:00 a.m. a la Directora Médica y Recepción con el porcentaje de citas recuperadas por lista de espera y citas salvadas por pago directo. | **Podría** | Cada lunes se genera y envía un resumen numérico con el conteo de espacios reasignados y autorizaciones gestionadas. | 4.2 |
| **RF-13** | **Portal web de autogestión para pacientes:** Desarrollo de una página web con formulario HTML para que los pacientes agenden directamente. | **No esta vez** | Excluido explícitamente por restricción del proyecto (cero páginas web ni HTML). | N/A |

---

## 2. Requisitos No Funcionales (Priorización MoSCoW)

| ID | Requisito No Funcional | Prioridad (MoSCoW) | Se cumple si… | Paquete EDT |
| :--- | :--- | :--- | :--- | :--- |
| **RNF-01** | **Control de acceso basado en roles (LFPDPPP):** Separación estricta de permisos entre Directora Médica, Médicos (solo sus propios pacientes) y Recepción (solo agenda y estatus administrativo, sin acceso clínico). *(Restricción)* | **Debe** | Una prueba de lectura con credenciales/rol de Recepción sobre la carpeta o tabla de resultados PDF devuelve error de permiso denegado (`403` / acceso restringido). | 1.3 |
| **RNF-02** | **Ejecución 100 % autónoma en la nube:** Todos los flujos deben operar en servidores en la nube sin depender de equipos locales encendidos ni disparos manuales. *(Restricción)* | **Debe** | Con la computadora apagada o desconectada, al inyectar los datos de prueba del cliente, los 3 procesos se ejecutan de inicio a fin. | 5.1 |
| **RNF-03** | **Techo presupuestal operativo:** El costo total mensual de los servicios en la nube utilizados no debe superar los $800.00 MXN/mes bajo el volumen operativo de la clínica. *(Restricción)* | **Debe** | La suma de tarifas vigentes de los planes contratados/calculados en la documentación de arquitectura es $\le \$800.00$ MXN/mes. | 1.2 |
| **RNF-04** | **Manejo seguro de credenciales:** Ninguna contraseña, token o llave de API debe estar escrita en texto plano dentro del código o los archivos exportados en GitHub. *(Restricción)* | **Debe** | Una revisión del repositorio en GitHub confirma que todas las credenciales se referencian mediante variables de entorno o almacenes de secretos de la plataforma. | 5.1 |

---

## 3. Estructura de Desglose del Trabajo (EDT)

Todos los paquetes de trabajo terminales están dimensionados a un esfuerzo máximo de **8 horas** para ejecución individual:

```mermaid
flowchart TD
    P0["Proyecto 2: Automatización Clínica<br/>(Total: 42 h)"]

    P0 --> F1["1. Inicio y Arquitectura"]
    P0 --> F2["2. Proceso 1: Gestión de Citas"]
    P0 --> F3["3. Proceso 2: Resultados Lab"]
    P0 --> F4["4. Proceso 3: Aseguradoras"]
    P0 --> F5["5. Integración y Cierre"]

    F1 --> W11["1.1 Acta, alcance y riesgos<br/>(4 h)"]
    F1 --> W12["1.2 Selección stack y nube<br/>(4 h)"]
    F1 --> W13["1.3 Modelo datos y roles LFPDPPP<br/>(4 h)"]

    F2 --> W21["2.1 Reglas sucursal y margen 10m<br/>(5 h)"]
    F2 --> W22["2.2 Recordatorio 24h y lista espera 3h<br/>(6 h)"]

    F3 --> W31["3.1 Lectura correo y parser PDF<br/>(5 h)"]
    F3 --> W32["3.2 Enrutamiento privado y cola horario<br/>(4 h)"]

    F4 --> W41["4.1 Validación seguro 48h antes<br/>(3 h)"]
    F4 --> W42["4.2 Aviso pago directo y encadenado<br/>(3 h)"]

    F5 --> W51["5.1 Pruebas integrales y errores<br/>(2 h)"]
    F5 --> W52["5.2 Video 3 min y acta cierre<br/>(2 h)"]
