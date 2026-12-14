# Flujo de los 3 procesos encadenados

```mermaid
flowchart TD
    CRON["Disparador: GitHub Actions<br/>cada 15 min, ciclos cada 60 s"] --> LEE["Leer buzón IMAP (correos no leídos)"]
    LEE --> CLAS{"Clasificar correo"}

    CLAS -->|"SOLICITUD CITA"| P1A
    CLAS -->|"CONFIRMO n"| P1C["Marcar cita Confirmada"]
    CLAS -->|"PDF adjunto"| P2A
    CLAS -->|"AUTORIZACION"| P3R["Registrar folio de autorización"]
    CLAS -->|"PAGO DIRECTO / REAGENDAR"| P3P["Actualizar estatus del seguro<br/>o liberar cita"]

    subgraph PROC1["PROCESO 1 · Citas"]
        P1A{"¿Médico atiende en esa sucursal<br/>ese día? (RF-01)"}
        P1A -->|No| P1X["Rechazar y proponer día/sucursal"]
        P1A -->|Sí| P1B{"¿Choca con margen de 10 min? (RF-02)"}
        P1B -->|Sí, pidió lista de espera| WL[("Lista de espera")]
        P1B -->|Sí| P1Y["Proponer primer hueco libre"]
        P1B -->|No| CITA[("Cita agendada")]
        CITA --> CONF["Correo de confirmación + Aviso de Privacidad (RF-03, RF-09)"]
        CITA --> REC["24 h antes: recordatorio (RF-03)"]
        REC --> T3{"¿Confirmó en 3 h?"}
        T3 -->|No| LIB["Cancelada por falta de confirmación<br/>y se asigna al primero de la lista (RF-04)"]
        WL --> LIB
        LIB --> CITA
        T3 -->|Sí| P1C
    end

    subgraph PROC3["PROCESO 3 · Aseguradoras"]
        CITA ==>|"citas con seguro"| V48{"48 h antes: ¿existe folio de<br/>autorización? (RF-07)"}
        AUT[("Autorizaciones")] --> V48
        P3R --> AUT
        V48 -->|Sí| OK["Autorizada"]
        V48 -->|No| AV["Aviso al paciente: pago directo o reagendar (RF-08)"]
        AV --> P3P
        P3P -->|REAGENDAR| LIB
    end

    subgraph PROC2["PROCESO 2 · Resultados de laboratorio"]
        P2A["Extraer nombre, folio y estudio del PDF (RF-05)"] --> P2B{"¿Paciente identificado<br/>sin ambigüedad?"}
        P2B -->|No / PDF ilegible| SA[("Sin asignar")] --> AD["Aviso a Directora (solo metadatos)"]
        P2B -->|Sí| P2C{"Médico de la próxima cita (RF-06)"}
        CITA ==>|"agenda del paciente"| P2C
        P2C -->|Sin médico| SA
        P2C --> RES[("Resultados · acceso por rol/RLS")]
        RES --> TURNO{"¿Médico en turno? (RF-10)"}
        TURNO -->|Sí| EM["Correo al médico tratante con PDF"]
        TURNO -->|No| COLA[("Cola · Encolado")] -->|"hora de entrada"| EM
    end

    P1A & P1B & CITA & AV & RES & EM --> BIT[("Bitácora inmutable (RF-11)")]
    BIT --> REP["Lunes 8:00: reporte a Directora y Recepción (RF-12)"]
```

## Qué recibe cada interesado

| Interesado | Qué recibe | Cuándo |
|---|---|---|
| Directora médica | Bitácora consultable (`v_bitacora_directora`); aviso de resultados sin asignar (solo metadatos); reporte semanal | Siempre / lunes 8:00 |
| Médicos | Resultado PDF **solo del paciente de su próxima cita**; nada fuera de su horario | Al entrar a su turno |
| Recepción | Agenda con descansos y lista de espera que se rellena sola; reporte semanal. Sin acceso a resultados | Continuo / lunes 8:00 |
| Pacientes | Confirmación, recordatorio 24 h, lugar liberado, aviso de pago directo; Aviso de Privacidad en el primer mensaje | Según el proceso |

## Cómo pasan los datos de un proceso al siguiente

* **Proceso 1 → Proceso 3:** la tabla `citas` (incluidas las reasignadas por lista de espera) es la entrada de la validación de seguro a 48 h.
* **Proceso 1 → Proceso 2:** la próxima cita del paciente determina quién es el médico tratante que recibe el resultado.
* **Proceso 3 → Proceso 1:** si el paciente responde `REAGENDAR`, la cita se libera y se ofrece a la lista de espera.
