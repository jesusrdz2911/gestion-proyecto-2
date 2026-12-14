# Misión 6: Control y Cambios

* **Consultor responsable:** Jesus Alejandro Rodriguez Ramirez (`jesusrdz2911`)
* Línea base: **42.0 h** de esfuerzo, **BAC = 42.0 h × $89.01 = $3,738.42 MXN** (sin reserva de gestión).

> **Nota de transparencia:** el VP (valor planeado) sale del Gantt. Los valores de **VG** y **CR** son **estimaciones** reconstruidas al cierre del proyecto, no horas registradas issue por issue en el tablero. Se dejan así, marcadas como estimadas, y se reconoce como lección aprendida que debieron registrarse desde el inicio.

## 1. Tablero

Un issue por paquete de la EDT (11 issues: 1.1 a 5.2), con responsable (`jesusrdz2911`), estimación PERT en horas e hito (Revisión 1, Revisión 2 o Entrega). Las horas reales se anotan en cada issue.

| Hito | Paquetes |
| :--- | :--- |
| Revisión 1 (2-dic) | 1.1, 1.2, 1.3 |
| Revisión 2 (4-dic) | 2.1, 2.2, 3.1, 3.2 |
| Entrega (7-dic) | 4.1, 4.2, 5.1, 5.2 |

## 2. Valor ganado por revisión

Fórmulas: **VP** = horas planificadas acumuladas a esa fecha según el Gantt; **VG** = horas planificadas de los paquetes terminados; **CR** = horas reales acumuladas; **SPI = VG / VP**; **CPI = VG / CR**. Tarifa: $89.01 MXN/h.

| Fecha | VP (h / MXN) | VG est. (h / MXN) | CR est. (h / MXN) | SPI | CPI | Qué hacemos |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| 2-dic (Rev. 1) | 12.0 h / $1,068.12 | 12.0 h / $1,068.12 | 13.0 h / $1,157.13 | **1.00** | **0.92** | Al día en calendario y ligeramente sobre costo. Mantener el ritmo y registrar mejor las horas |
| 4-dic (Rev. 2) | 32.0 h / $2,848.32 | 28.0 h / $2,492.28 | 31.0 h / $2,759.31 | **0.88** | **0.90** | Atraso por 3.2 (sin terminar). Priorizar 3.2 y 4.1, que alimentan la ruta crítica; 3.2 tiene holgura de 8 h |
| 7-dic (Entrega) | 40.0 h / $3,560.40 | 38.0 h / $3,382.38 | 44.0 h / $3,916.44 | **0.95** | **0.86** | Terminar 5.1 y 5.2. Recortar pruebas manuales. Pronóstico de costo final: EAC = BAC / CPI |
| 13-dic (Cierre real) | 42.0 h / $3,738.42 | 42.0 h / $3,738.42 | 48.0 h / $4,272.48 | **1.00** | **0.88** | Proyecto completo. EAC = $4,272.48 supera por $160.22 la reserva de $373.84. Registrar en lecciones aprendidas |

Estas cifras se calcularon así: CPI = VG/CR (por ejemplo, 38.0/44.0 = 0.86) y SPI = VG/VP (por ejemplo, 38.0/40.0 = 0.95). EAC al cierre = 3,738.42 / 0.875 = 4,272.48.

## 3. Solicitud de cambio formal

> **EJEMPLO TRABAJADO (SC-01).** Muestra el método de evaluación de un cambio. La solicitud de cambio real del cliente va en la sección 3.1.

| Campo | Contenido |
| :--- | :--- |
| **ID / fecha** | SC-01 / 4-dic-2026 (ejemplo) |
| **Qué se pide** | *Ejemplo:* reducir la ventana de confirmación de 3 h a 2 h y enviar el recordatorio 36 h antes en vez de 24 h |
| **Requisitos afectados** | RF-03 y RF-04 (cambian sus criterios "se cumple si…") |
| **Impacto en alcance** | Sin funciones nuevas. Se modifican dos parámetros y los criterios de aceptación. Nuevo paquete **2.3 "Parametrizar ventanas y repetir pruebas"** |
| **Impacto en tiempo** | +1.0 h (O=0.5, M=1.0, P=1.5 → PERT = 1.0 h). Va en la ruta crítica después de 2.2: ruta crítica de 33.0 h a **34.0 h** |
| **Impacto en costo de construcción** | +1.0 h × $89.01 = **+$89.01 MXN**. BAC pasa de $3,738.42 a **$3,827.43** |
| **Impacto en costo de operación** | $0.00 adicional (solo cambian variables de entorno `RECORDATORIO_HORAS` y `ESPERA_CONFIRMACION_MIN`) |
| **Riesgos** | Menos tiempo para confirmar implica más cancelaciones por falta de confirmación (se compensa con la lista de espera). Riesgo nuevo de baja exposición (P2 × I2 = 4) |
| **Alternativas** | A) Rechazar. B) Aprobar solo la ventana de 2 h. C) Aprobar ambos cambios como parámetros |
| **Recomendación** | **C.** El costo es de 1 h y no hay costo de operación, porque el sistema ya lee los tiempos de configuración |
| **Decisión del cliente** | *[Pendiente: aprobada / rechazada]* |
| **Si se aprueba** | Actualizar `2-alcance.md` (RF-03, RF-04 y EDT 2.3), `3-cronograma.md` (PERT, Gantt y presupuesto) y las pruebas `test_rf03` y `test_rf04` |

### 3.1 Solicitud de cambio real del cliente

> Llenar con lo que pidió el docente en la Revisión 2. Si todavía no lo pidió, dejar esta tabla pendiente.

| Campo | Contenido |
| :--- | :--- |
| **ID / fecha** | SC-02 / *[completar]* |
| **Qué se pide** | *[completar]* |
| **Requisitos afectados** | *[completar]* |
| **Impacto en alcance** | *[completar]* |
| **Impacto en tiempo** | *[completar: horas O / M / P → PERT; ¿cambia la ruta crítica?]* |
| **Impacto en costo de construcción** | *[completar: horas × $89.01]* |
| **Impacto en costo de operación** | *[completar]* |
| **Riesgos** | *[completar]* |
| **Alternativas** | *[completar]* |
| **Recomendación** | *[completar]* |
| **Decisión del cliente** | *[completar: aprobada / rechazada]* |
