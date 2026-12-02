# Misión 1: Acta de Constitución y Análisis de Interesados

## 1. Acta de Constitución del Proyecto

* **Proyecto:** Automatización de gestión de citas, resultados de laboratorio y autorizaciones de aseguradoras.
* **Cliente:** Clínica de Especialidades (4 médicos y 2 sucursales).
* **Consultora:** Soluciones de Automatización Clínica (SAC)
* **Integrantes:*
  * Jesus Alejandro Rodriguez Ramirez (`jesusrdz2911`)
* **Fecha límite de entrega:** Lunes 7 de diciembre de 2026, 7:00 a.m.

### Propósito del proyecto
Automatizar de extremo a extremo la operación administrativa de la clínica conectando el agendamiento de pacientes, la recepción y asignación confidencial de resultados clínicos de laboratorio y la validación de autorizaciones médicas con aseguradoras, eliminando la captura manual y garantizando el cumplimiento de la Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP).

### Objetivos medibles
1. **Agendamiento y ocupación:** Reducir a menos de 15 minutos el tiempo de reasignación de espacios cancelados o no confirmados mediante lista de espera automatizada, respetando el 100 % de los bloques de descanso médico.
2. **Confidencialidad y entrega de resultados:** Garantizar que el 100 % de los resultados de laboratorio en PDF recibidos por correo se vinculen al expediente correcto y se notifiquen exclusivamente al médico tratante antes de la consulta.
3. **Control de aseguradoras:** Verificar automáticamente el 100 % de las autorizaciones de seguros al menos 48 horas antes de la cita, notificando de inmediato al paciente en caso de ausencia para evitar pérdidas de consulta.
4. **Eficiencia presupuestal:** Mantener el costo operativo mensual de toda la arquitectura en la nube igual o por debajo de **$800.00 MXN/mes**.

### Alcance general (Qué entra)
* **Proceso 1 (Citas):** Recepción de solicitudes, validación de disponibilidad por médico y sucursal (considerando que cada médico atiende en sucursales distintas según el día), confirmación automática, envío de recordatorio 24 h antes y liberación a lista de espera si no hay respuesta en 3 h.
* **Proceso 2 (Resultados externos):** Lectura automática de correos de laboratorios con archivos PDF adjuntos, extracción de datos de identificación, asociación al paciente y alerta privada únicamente a su médico tratante antes de su siguiente cita.
* **Proceso 3 (Aseguradoras):** Validación de estatus de autorización previa 48 h antes de la cita para pacientes asegurados y envío de aviso automático al paciente si no existe autorización, solicitando confirmación de pago directo.
* **Cumplimiento normativo:** Envío de aviso de privacidad y control de acceso estricto basado en roles (Directora, Recepción, Médicos).

### Exclusiones (Qué queda fuera)
* Desarrollo de páginas web, portales de pacientes o interfaces en HTML.
* Conexión a bases de datos o cuentas reales de pacientes, médicos o clínicas (se operará únicamente con datos ficticios de prueba).
* Chatbots conversacionales abiertos; cualquier uso de IA se limitará exclusivamente a pasos internos de extracción o clasificación de datos.
* Gestión de facturación electrónica (CFDI) o cobros en terminal bancaria.

### Supuestos
* Los laboratorios externos envían los resultados en formato PDF legible por correo electrónico con al menos un identificador del paciente (nombre completo, ID o folio).
* Los médicos cuentan con horarios y asignación de sucursal fijos por día de la semana.
* Los datos de entrada proporcionados por el cliente/docente respetan la estructura acordada para las pruebas de aceptación.

### Presupuesto y Criterio de Éxito
* **Presupuesto máximo de operación mensual:** $800.00 MXN/mes en servicios en la nube.
* **Criterio de éxito:** Ejecución 100 % autónoma en la nube de los tres procesos encadenados utilizando datos de prueba desconocidos proporcionados el día de la evaluación, sin intervención humana ni errores de privacidad o traslape de horarios, logrando la firma del acta de aceptación.

---

## 2. Análisis de Interesados (Matriz Poder / Interés)

| Interesado | Poder | Interés | Qué quiere | Qué cede | Estrategia de gestión |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Directora médica** | Alto | Alto | Que ningún resultado de laboratorio se pierda y que exclusivamente el médico tratante tenga acceso a ellos (cumplimiento LFPDPPP). | Acepta delegar el control manual y permitir que el flujo automatizado enrute documentos clínicos, siempre que exista registro de auditoría y permisos restringidos por rol. | **Gestionar de cerca:** Involucrarla en la validación de reglas de privacidad, permisos de carpetas/bases de datos y formato de reportes de auditoría. |
| **Médicos (4 especialistas)** | Alto | Alto | Contar con 10 minutos libres obligatorios entre consultas y no recibir ninguna notificación fuera de su horario laboral. | Ceden el control manual de su agenda y aceptan que el sistema asigne pacientes de la lista de espera de forma automática sin pedirles autorización previa, siempre que sea dentro de su horario. | **Gestionar de cerca:** Configurar reglas duras en el calendario que bloqueen los 10 minutos de colchón y encolen notificaciones fuera de turno hasta su siguiente hora de entrada. |
| **Recepción** | Bajo | Alto | Llenar todos los espacios disponibles de la agenda en ambas sucursales para maximizar la atención. | Cede la posibilidad de agendar citas "empalmadas" o sin descanso médico, así como el envío de avisos fuera del horario laboral de los doctores. | **Mantener informado:** Proveer visibilidad clara de los huecos reales disponibles y automatizar la lista de espera para que la agenda se llene sola sin carga operativa manual. |

---

## 3. Resolución del Conflicto Principal

### Descripción del conflicto
Existe una tensión directa entre **Recepción**, que busca ocupar el 100 % del tiempo disponible de los consultorios para maximizar citas, los **Médicos**, quienes exigen 10 minutos de descanso entre cada paciente y desconexión total fuera de su horario laboral, y la **Directora médica**, que prioriza la seguridad de la información sobre la velocidad operativa.

### Acuerdo y concesiones por parte
El flujo automatizado aplicará reglas de negocio estrictas que equilibran las tres posturas mediante concesiones explícitas:
1. **Recepción cede** la asignación discrecional de horarios: el sistema impedirá agendar citas consecutivas sin el margen de 10 minutos y bloqueará el envío inmediato de mensajes a médicos fuera de turno. A cambio, obtiene un motor automático de **lista de espera** que rellena cancelaciones en tiempo real.
2. **Los Médicos ceden** la aprobación caso por caso de los pacientes reasignados desde la lista de espera, aceptando la ocupación automática de sus bloques activos a cambio de garantizar su descanso de 10 minutos entre consultas y el silencio absoluto de notificaciones fuera de su jornada.
3. **La Directora médica cede** la revisión manual de cada documento recibido, confiando en la clasificación automatizada, a cambio de que el sistema aplique segregación de permisos por rol (impidiendo que Recepción vea resultados clínicos) y adjunte el aviso de privacidad en cada interacción con el paciente.
