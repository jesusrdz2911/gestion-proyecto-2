"""Buzón de correo: implementación real (IMAP/SMTP) y en memoria (pruebas)."""
import imaplib
import os
import smtplib
from dataclasses import dataclass, field
from email import message_from_bytes, policy
from email.message import EmailMessage


@dataclass
class Correo:
    message_id: str
    remitente: str
    asunto: str
    cuerpo: str
    adjuntos: list = field(default_factory=list)  # [(nombre, bytes)]
    uid: str | None = None


class BuzonMemoria:
    """Buzón falso para pruebas: no sale a internet."""

    def __init__(self):
        self.entrada: list[Correo] = []
        self.enviados: list[dict] = []
        self.fallar_a: set[str] = set()

    def fetch_nuevos(self):
        nuevos, self.entrada = self.entrada, []
        return nuevos

    def marcar_leido(self, correo):
        pass

    def enviar(self, destino, asunto, cuerpo, adjuntos=None):
        if destino in self.fallar_a:
            raise ConnectionError(f"SMTP simulado caído para {destino}")
        self.enviados.append({"a": destino, "asunto": asunto, "cuerpo": cuerpo, "adjuntos": adjuntos or []})

    def a(self, destino):
        return [m for m in self.enviados if m["a"] == destino]


class BuzonReal:
    """Gmail (u otro) por IMAP/SMTP. Usuario y contraseña de aplicación vienen de secretos."""

    def __init__(self):
        e = os.environ
        self.imap_host = e.get("IMAP_HOST", "imap.gmail.com")
        self.smtp_host = e.get("SMTP_HOST", "smtp.gmail.com")
        self.usuario = e["MAIL_USER"]
        self.clave = e["MAIL_APP_PASSWORD"]

    def fetch_nuevos(self):
        salida = []
        with imaplib.IMAP4_SSL(self.imap_host) as im:
            im.login(self.usuario, self.clave)
            im.select("INBOX")
            _, datos = im.uid("search", None, "UNSEEN")
            for uid in datos[0].split():
                _, partes = im.uid("fetch", uid, "(BODY.PEEK[])")
                msg = message_from_bytes(partes[0][1], policy=policy.default)
                cuerpo_msg = msg.get_body(preferencelist=("plain", "html"))
                adj = []
                for p in msg.iter_attachments():
                    nombre = p.get_filename() or "adjunto"
                    if p.get_content_type() == "application/pdf" or nombre.lower().endswith(".pdf"):
                        adj.append((nombre, p.get_content()))
                salida.append(Correo(
                    message_id=(msg["Message-ID"] or f"uid-{uid.decode()}").strip(),
                    remitente=(msg["From"].addresses[0].addr_spec if msg["From"] and msg["From"].addresses else ""),
                    asunto=str(msg["Subject"] or ""),
                    cuerpo=cuerpo_msg.get_content() if cuerpo_msg else "",
                    adjuntos=adj,
                    uid=uid.decode(),
                ))
        return salida

    def marcar_leido(self, correo):
        if not correo.uid:
            return
        with imaplib.IMAP4_SSL(self.imap_host) as im:
            im.login(self.usuario, self.clave)
            im.select("INBOX")
            im.uid("store", correo.uid, "+FLAGS", "\\Seen")

    def enviar(self, destino, asunto, cuerpo, adjuntos=None):
        m = EmailMessage()
        m["From"], m["To"], m["Subject"] = self.usuario, destino, asunto
        m.set_content(cuerpo)
        for nombre, datos in adjuntos or []:
            m.add_attachment(datos, maintype="application", subtype="pdf", filename=nombre)
        with smtplib.SMTP_SSL(self.smtp_host, 465) as s:
            s.login(self.usuario, self.clave)
            s.send_message(m)
