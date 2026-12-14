"""Configuración. Credenciales SOLO por variables de entorno (RNF-04)."""
import os
from dataclasses import dataclass
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class Config:
    tz: ZoneInfo = ZoneInfo("America/Mexico_City")
    buffer_min: int = 10                  # RF-02
    duracion_cita_min: int = 30
    recordatorio_horas: float = 24        # RF-03
    espera_confirmacion_min: float = 180  # RF-04 (3 h)
    seguro_horas: float = 48              # RF-07
    clinica: str = "Clínica de Especialidades"
    aviso_url: str = "https://github.com/jesusrdz2911/gestion-proyecto-2/blob/main/flujo/aviso-privacidad.md"
    directora_email: str = "directora@example.invalid"
    recepcion_email: str = "recepcion@example.invalid"

    @classmethod
    def desde_entorno(cls) -> "Config":
        e = os.environ.get
        return cls(
            buffer_min=int(e("BUFFER_MIN", 10)),
            duracion_cita_min=int(e("DURACION_CITA_MIN", 30)),
            recordatorio_horas=float(e("RECORDATORIO_HORAS", 24)),
            espera_confirmacion_min=float(e("ESPERA_CONFIRMACION_MIN", 180)),
            seguro_horas=float(e("SEGURO_HORAS", 48)),
            aviso_url=e("AVISO_PRIVACIDAD_URL", cls.aviso_url),
            directora_email=e("DIRECTORA_EMAIL", cls.directora_email),
            recepcion_email=e("RECEPCION_EMAIL", cls.recepcion_email),
        )
