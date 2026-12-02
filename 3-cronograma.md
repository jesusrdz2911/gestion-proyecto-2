# Misión 3: Cronograma, Ruta Crítica y Presupuestos

* **Consultor responsable:** Jesus Alejandro Rodriguez Ramirez (`jesusrdz2911`)
* **Fecha de consulta de tarifas y precios:** 2 de diciembre de 2026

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
