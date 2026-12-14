# Misión 3: Cronograma, Ruta Crítica y Presupuestos

* **Consultor responsable:** Jesus Alejandro Rodriguez Ramirez (`jesusrdz2911`)
* **Fecha de consulta de tarifas y precios:** 13 de diciembre de 2026

## 1. Estimación PERT y Ruta Crítica

Fórmula aplicada para la duración esperada:
$$E = \frac{O + 4M + P}{6}$$

| Paquete EDT | Descripción del Paquete | O (h) | M (h) | P (h) | Esperada (h) | Depende de | ¿Ruta crítica? |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1.1** | Acta, alcance y riesgos | 3.0 | 4.0 | 5.0 | **4.0** | — | **Sí** |
| **1.2** | Selección de stack y nube | 3.0 | 4.0 | 5.0 | **4.0** | 1.1 | **Sí** |
| **1.3** | Modelo de datos y roles LFPDPPP | 3.0 | 4.0 | 5.0 | **4.0** | 1.2 | **Sí** |
| **2.1** | Reglas de sucursal y margen 10 min | 4.0 | 5.0 | 6.0 | **5.0** | 1.3 | **Sí** |
| **2.2** | Recordatorio 24 h y lista espera 3 h | 5.0 | 6.0 | 7.0 | **6.0** | 2.1 | **Sí** |
| **3.1** | Lectura correo y parser PDF | 4.0 | 5.0 | 6.0 | **5.0** | 1.3 | No |
| **3.2** | Enrutamiento privado y cola horario | 3.0 | 4.0 | 5.0 | **4.0** | 3.1 | No |
| **4.1** | Validación seguro 48 h antes | 2.0 | 3.0 | 4.0 | **3.0** | 2.2 | **Sí** |
| **4.2** | Aviso pago directo y encadenado | 2.0 | 3.0 | 4.0 | **3.0** | 3.2, 4.1 | **Sí** |
| **5.1** | Pruebas integrales y manejo de errores | 1.5 | 2.0 | 2.5 | **2.0** | 4.2 | **Sí** |
| **5.2** | Video 3 min y acta de cierre | 1.5 | 2.0 | 2.5 | **2.0** | 5.1 | **Sí** |
| **Total** | **Esfuerzo total acumulado** | | | | **42.0 h** | | **Ruta crítica: 33.0 h** |

### Análisis de la Ruta Crítica
* **Secuencia crítica:** `1.1 -> 1.2 -> 1.3 -> 2.1 -> 2.2 -> 4.1 -> 4.2 -> 5.1 -> 5.2`
* **Duración mínima del proyecto (Ruta Crítica):** **33.0 horas** de trabajo efectivo.
* **Holgura del Proceso 2 (`3.1 -> 3.2`):** Cuenta con una holgura de **8.0 horas**, ya que puede desarrollarse en paralelo mientras se construyen los paquetes `2.1`, `2.2` y `4.1`, antes de converger en el encadenamiento final (`4.2`).

---

## 2. Diagrama de Gantt (Mermaid)

```mermaid
gantt
    title Cronograma de Ejecución - Proyecto 2 (Clínica de Especialidades)
    dateFormat YYYY-MM-DD
    axisFormat %d/%m

    section 1. Inicio y Arquitectura
    1.1 Acta, alcance y riesgos (4h)       :crit, w11, 2026-11-30, 1d
    1.2 Selección stack y nube (4h)        :crit, w12, after w11, 1d
    1.3 Modelo datos y roles LFPDPPP (4h)  :crit, w13, after w12, 1d

    section 2. Proceso 1: Citas
    2.1 Reglas sucursal y margen 10m (5h)  :crit, w21, after w13, 1d
    2.2 Recordatorio 24h y espera 3h (6h)  :crit, w22, after w21, 1d

    section 3. Proceso 2: Resultados Lab
    3.1 Lectura correo y parser PDF (5h)   :w31, after w13, 1d
    3.2 Enrutamiento privado y cola (4h)   :w32, after w31, 1d

    section 4. Proceso 3: Aseguradoras
    4.1 Validación seguro 48h antes (3h)   :crit, w41, after w22, 1d
    4.2 Aviso pago directo y enlace (3h)   :crit, w42, after w41, 1d

    section 5. Integración y Cierre
    5.1 Pruebas integrales y errores (2h)  :crit, w51, after w42, 1d
    5.2 Video 3 min y acta cierre (2h)     :crit, w52, after w51, 1d

---

## 3. Presupuestos

### 3.1 Presupuesto de construcción

| Concepto | Valor | Fuente / cálculo |
| :--- | ---: | :--- |
| Esfuerzo total (suma de duraciones PERT, sección 1) | 42.0 h | Tabla PERT |
| Tarifa por hora (programador junior, México) | $89.01 MXN/h | [Jooble México, salario de programador junior: $15,131/mes y $89.01/h, dato fechado 9-dic-2026](https://mx.jooble.org/salary/programador+junior). Consultado el 13-dic-2026 |
| **Costo base de construcción** | **$3,738.42 MXN** | 42.0 h × $89.01 |
| Reserva de gestión (10 % por incertidumbre del pesimista) | $373.84 MXN | 10 % del costo base |
| **Presupuesto de construcción (BAC)** | **$4,112.26 MXN** | Base + reserva |

Nota: la tarifa es de un perfil junior porque la consultoría es individual y de alcance acotado. La tarifa es una aproximación basada en ofertas de empleo, no una cotización.

### 3.2 Presupuesto de operación mensual

Volumen real del cliente (supuestos del acta): 4 médicos, 2 sucursales, aprox. 616 citas/mes (4 médicos × 7 consultas/día × 22 días), aprox. 150 PDF de laboratorio/mes y unos 123 pacientes con seguro/mes. El flujo envía menos de 3,000 correos/mes, es decir unos 100 al día, contra el límite de 500/día de Gmail.

Tipo de cambio: **$19.9222 MXN/USD** (FIX de Banxico del 11-dic-2026, [Banxico](https://www.banxico.org.mx/apps/dao-web/4/52/Fix48.html?fecha=09-12-2026), consultado el 13-dic-2026).

| Servicio | Plan | Precio publicado | MXN/mes | Fuente (consultada 13-dic-2026) |
| :--- | :--- | :--- | ---: | :--- |
| GitHub Actions | Repositorio **público**, runners estándar | Uso gratuito en repos públicos | $0.00 | [Docs de GitHub: facturación de Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) |
| Supabase (PostgreSQL) | Free: 500 MB, 2 proyectos, se pausa tras 1 semana sin actividad | $0 | $0.00 | [Supabase pricing](https://supabase.com/pricing.md) |
| Gmail (IMAP/SMTP) | Cuenta dedicada, contraseña de aplicación | $0, límite de 500 correos/día | $0.00 | [Google: límites de envío](https://support.google.com/mail/answer/22839) |
| **Total operación (plan elegido)** | | | **$0.00** | Cumple RNF-03 (≤ $800.00) |
| *Escenario de contingencia: Supabase Pro* | Desde $25 USD/mes | $25 × 19.9222 | *$498.06* | [Supabase pricing](https://supabase.com/pricing.md) |
| **Total operación (contingencia)** | | | **$498.06** | Sigue ≤ $800.00 (margen de $301.94) |

**Lectura:** aun si el plan gratuito de Supabase resultara insuficiente (por ejemplo, por la pausa por inactividad), el costo mensual con Supabase Pro sería de $498.06 MXN, dentro del techo de $800.00 MXN. El archivo [`flujo/costos.json`](flujo/costos.json) guarda estas cifras y una prueba automática verifica el techo.
