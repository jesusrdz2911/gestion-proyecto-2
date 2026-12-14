# Archivo de versiones del flujo

| Versión | Qué cambió |
|---|---|
| v0.1 | Esquema de BD con roles, RLS y bitácora inmutable (`schema.sql`) |
| v0.2 | Proceso 1: reglas de sucursal/día, margen de 10 min, recordatorio 24 h, lista de espera 3 h |
| v0.3 | Proceso 2: lectura de PDFs, extracción, asignación al médico tratante, cola por horario |
| v0.4 | Proceso 3: validación de autorización 48 h, aviso de pago directo, encadenamiento con Proceso 1 |
| v0.5 | Orquestador (`runner.py`), workflow de GitHub Actions, reporte semanal |
| v1.0 | 19 pruebas automáticas en verde; documentación de despliegue |

Versiones de dependencias: ver `requirements.txt` (exactas). Python 3.12 en la nube.

Nota: cada cambio al flujo se exporta (el código **es** el flujo) y se sube con un commit.
