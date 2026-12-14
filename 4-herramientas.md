# Misión 4: Herramientas y Arquitectura

* **Consultor responsable:** Jesus Alejandro Rodriguez Ramirez (`jesusrdz2911`)
* **Fecha de consulta de precios y límites:** 13 de diciembre de 2026
* **Tipo de cambio:** $19.9222 MXN/USD ([Banxico FIX 11-dic-2026](https://www.banxico.org.mx/apps/dao-web/4/52/Fix48.html?fecha=09-12-2026))

## 1. Comparación de 4 opciones (matriz ponderada)

Escala de 1 (peor) a 5 (mejor). Peso total = 100.

| Criterio | Peso | A. n8n Cloud | B. Make | C. Pipedream | D. GitHub Actions + Supabase + Gmail |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Cumple restricciones (roles LFPDPPP, aviso, horarios) | 20 | 3 | 2 | 3 | **5** |
| Tiene los disparadores necesarios (correo, tiempo, eventos) | 15 | 5 | 4 | 5 | 4 |
| Corre en la nube sin equipos locales | 10 | 5 | 5 | 5 | 5 |
| Costo mensual con el volumen del cliente | 20 | 3 | 3 | 1 | **5** |
| Límites del plan gratuito | 10 | 1 | 2 | 1 | 3 |
| Dependencia del proveedor | 10 | 3 | 2 | 3 | **4** |
| Exportable a GitHub | 15 | 4 | 2 | 3 | **5** |
| **Total ponderado (sobre 5)** | **100** | **3.45** | **2.80** | **2.90** | **4.55** |

### Datos que sustentan las calificaciones

| Opción | Precio y límites consultados | Costo mensual para este cliente |
| :--- | :--- | :--- |
| **A. n8n Cloud** | Starter 20 €/mes (facturación anual) con 2,500 ejecuciones; Pro 50 €/mes con 10,000. La página consultada ([n8n.io/pricing](https://n8n.io/pricing)) no muestra un plan gratuito de nube. Con lectura de correo cada 15 min ya serían unas 2,880 ejecuciones/mes, más que las 2,500 incluidas. | ≈ $418 MXN (20 € × 20.92, referencia aproximada de [Wise](https://wise.com/es/currency-converter/eur-to-mxn-rate), sin marca de hora). El Starter se quedaría corto de ejecuciones, así que habría que subir a Pro (50 € ≈ $1,046 MXN, fuera del techo) |
| **B. Make** | Gratis: 1,000 créditos/mes ([make.com/pricing](https://www.make.com/en/pricing)); intervalo mínimo de 15 min en gratis y de 1 min en Core según [esta guía](https://dev.to/trackstack/makecom-pricing-2026-what-operations-actually-cost-and-the-math-most-guides-skip-50bn), que lista Core en $10.59 USD/mes con 10,000 operaciones (facturación anual) | ≈ $211 MXN (Core). Las 10,000 operaciones no alcanzan para leer el correo cada pocos minutos más los pasos de cada proceso |
| **C. Pipedream** | Free: créditos de uso solo para desarrollo; Startup $99 USD/mes anual o $150 mensual con 10,000 créditos ([vía Zapier](https://zapier.com/blog/pipedream-pricing/)) | ≈ $1,972 MXN anual o $2,988 MXN mensual: **rebasa $800** |
| **D. GitHub Actions + Supabase + Gmail** | Actions gratis en repos públicos ([docs](https://docs.github.com/en/billing/concepts/product-billing/github-actions)); Supabase Free 500 MB y pausa tras 1 semana sin actividad, Pro desde $25 USD ([pricing](https://supabase.com/pricing.md)); Gmail 500 correos/día ([Google](https://support.google.com/mail/answer/22839)) | **$0 MXN** (contingencia con Supabase Pro: $498.06) |

### Por qué gana la opción D

1. **Restricción legal (LFPDPPP):** PostgreSQL permite permisos por rol y *Row Level Security* de forma nativa. Recepción recibe "permiso denegado" sobre los resultados y cada médico solo ve los suyos, a nivel de base de datos y no solo en el código. En las otras opciones habría que contratar una base de datos aparte y los datos de salud pasarían por sus servidores.
2. **Costo:** $0 contra $418 a $1,972 MXN/mes.
3. **Portabilidad:** todo el flujo es código en el repositorio. Si Supabase subiera de precio, se migra a cualquier PostgreSQL con `schema.sql`.

**Debilidades que se aceptan y se gestionan** (ver [5-riesgos.md](5-riesgos.md)):
* El cron de GitHub tiene un mínimo de 5 minutos y no garantiza puntualidad. Puede retrasarse o saltarse ejecuciones en horas de alta carga. Se mitiga con ciclos internos de 60 s dentro de cada ejecución de 15 min.
* En repositorios públicos, GitHub desactiva los workflows programados tras 60 días sin actividad ([guía](https://cronuru.com/guides/github-actions-scheduled-workflows), observación de terceros). Se mitiga con un commit periódico.
* Supabase Free pausa el proyecto tras 1 semana sin actividad. Los ciclos de 60 s mantienen actividad constante.

## 2. Ficha del stack

| Pieza | Tipo | Versión exacta | Qué hace | Alternativa descartada |
| :--- | :--- | :--- | :--- | :--- |
| Python | Lenguaje de programación | 3.12 (Actions); probado también en 3.13 | Escribe toda la lógica de los 3 procesos | JavaScript/Node: sin ventaja para este caso |
| psycopg | Librería | 3.3.10 | Conexión a PostgreSQL | SQLAlchemy: más capas de las necesarias |
| pypdf | Librería | 6.17.0 | Extrae el texto de los PDF de laboratorio | OCR/IA: innecesario porque los PDF son digitales |
| imaplib / smtplib / email | Librería estándar de Python | Incluida con Python 3.12 | Leen el buzón y envían correos | SendGrid/Resend: costo y dependencia extra |
| PostgreSQL | Servicio (Supabase Free) | Versión administrada por Supabase; las pruebas locales usaron 16.15 | Guarda citas, resultados y bitácora, con roles y RLS | Google Sheets: sin permisos por fila ni bitácora inmutable |
| Gmail IMAP/SMTP | Servicio / protocolo | IMAP4rev1 / SMTP sobre SSL (puerto 465) | Entrada de solicitudes y PDF, y salida de avisos | WhatsApp API: costo y verificación de negocio |
| GitHub Actions | Servicio (herramienta de automatización) | `actions/checkout@v4`, `actions/setup-python@v5` | Ejecuta el flujo en la nube sin computadoras encendidas | Servidor propio (VPS): costo y mantenimiento |
| GitHub Secrets | Servicio | n/a | Guarda `DATABASE_URL`, `MAIL_USER` y `MAIL_APP_PASSWORD` fuera del código | Archivo `.env` en el repositorio: viola RNF-04 |
| Mermaid | Formato de datos / diagramas | Renderizado de GitHub | Diagramas del flujo, EDT y Gantt | Imágenes: no se versionan bien |
| CSV | Formato de datos | n/a | Catálogo de médicos y horarios (`flujo/datos/`) | JSON: menos legible para el cliente |
| pytest y reportlab | Librerías de prueba | 9.1.1 y 5.0.1 | Pruebas automáticas y generación de PDF de prueba | Pruebas manuales |

Regla del proyecto: si no se sabe explicar una pieza, no va. Por eso no se usó IA en el flujo: la extracción del PDF es por reglas auditables.

## 3. Arquitectura

```mermaid
flowchart LR
    subgraph ENTRADAS["Entradas (correo)"]
        PAC["Paciente<br/>SOLICITUD CITA / CONFIRMO / PAGO DIRECTO"]
        LAB["Laboratorio<br/>correo con PDF"]
        ASE["Aseguradora<br/>AUTORIZACION"]
    end

    GM[("Buzón Gmail<br/>IMAP")]
    PAC --> GM
    LAB --> GM
    ASE --> GM

    subgraph NUBE["Nube de GitHub"]
        GA["GitHub Actions<br/>cron 15 min + ciclos de 60 s"]
        SEC["GitHub Secrets<br/>(credenciales)"]
        REPO["Repositorio gestion-proyecto-2<br/>código y esquema SQL"]
        REPO --> GA
        SEC --> GA
    end

    GM -->|"leer no leídos"| GA
    GA <-->|"SQL con roles y RLS"| DB[("Supabase PostgreSQL<br/>citas · resultados · bitácora")]

    GA -->|"SMTP"| OUT["Salidas por correo"]
    OUT --> P1["Pacientes<br/>confirmación, recordatorio,<br/>pago directo + Aviso de Privacidad"]
    OUT --> P2["Médico tratante<br/>resultado con PDF, solo en turno"]
    OUT --> P3["Directora y Recepción<br/>reporte semanal / sin asignar"]
    DB -.->|"vista v_bitacora_directora"| DIR["Directora médica<br/>consulta de auditoría"]
```

**Dónde se guardan los datos:** en PostgreSQL (Supabase). **Dónde llegan los avisos:** por correo, a cada interesado según su rol. **Dónde corre:** en los runners de GitHub Actions.

## 4. Decisiones de diseño

| # | Qué había que decidir | Opciones | Qué se eligió | Consecuencia |
| :--- | :--- | :--- | :--- | :--- |
| D1 | Cómo leer los PDF de laboratorio | (a) IA/LLM; (b) OCR; (c) texto con `pypdf` y expresiones regulares | **(c)** | Costo $0 y comportamiento auditable. Un PDF con formato distinto no se extrae. En ese caso va a "sin asignar" y se avisa a la Directora, sin perderse |
| D2 | Cómo cumplir "tiempo casi real" con el cron de GitHub | (a) cron cada 5 min; (b) cron cada 15 min con ciclos de 60 s dentro de cada ejecución | **(b)** | Latencia de unos 60 s aunque el cron se retrase. Consume más minutos de Actions, gratis en repo público. Obliga a que el repositorio sea público y sin datos reales |
| D3 | Dónde imponer la separación de roles | (a) solo en el código; (b) permisos y RLS en la base de datos | **(b)** | Aunque falle el código, Recepción no puede leer resultados (error de privilegios). Hay que mantener `schema.sql` al día |
| D4 | Qué hacer cuando se libera un lugar | (a) ofrecer y esperar respuesta del siguiente paciente; (b) reasignar automáticamente | **(b)** | Cumple el objetivo de menos de 15 min y no depende de que alguien conteste. Los médicos ya cedieron la aprobación caso por caso (acta). El paciente reasignado confirma 24 h antes |
| D5 | Canal de avisos | (a) correo; (b) WhatsApp/SMS | **(a)** | Gratis y sin verificación de negocio. Menor alcance que WhatsApp |
| D6 | Quién es el médico tratante de un resultado | (a) el último médico; (b) el de la próxima cita | **(b)**, con el último como respaldo | Cumple "antes de su siguiente cita". Sin ninguna cita, el resultado queda sin asignar |
