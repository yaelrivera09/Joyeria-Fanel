import smtplib
import random
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from config import MAIL_USERNAME, MAIL_PASSWORD, MAIL_FROM_NAME, MAIL_SERVER, MAIL_PORT

logger = logging.getLogger(__name__)


def generar_pin():
    return str(random.randint(100000, 999999))


def enviar_pin(destinatario: str, nombre: str, pin: str) -> bool:
    asunto = f"Tu código de verificación — {MAIL_FROM_NAME}"
    html = f"""
<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#f7f5f2;font-family:'Segoe UI',sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f7f5f2;padding:40px 20px;">
    <tr><td align="center">
      <table width="100%" style="max-width:480px;background:#ffffff;border-radius:16px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,.08);">
        <tr>
          <td style="background:#1a1a1a;padding:28px 32px;text-align:center;">
            <p style="margin:0;font-size:22px;font-weight:800;letter-spacing:3px;color:#f5d78a;">✦ {MAIL_FROM_NAME.upper()}</p>
          </td>
        </tr>
        <tr>
          <td style="padding:36px 32px;text-align:center;">
            <p style="margin:0 0 8px;font-size:18px;font-weight:700;color:#1a1a1a;">Hola, {nombre} 👋</p>
            <p style="margin:0 0 28px;font-size:14px;color:#888;line-height:1.6;">
              Usa el siguiente código para confirmar tu cuenta.<br>
              Válido por <strong>10 minutos</strong>.
            </p>
            <div style="display:inline-block;background:#f7f5f2;border:2px dashed #b8860b;border-radius:12px;padding:20px 40px;margin-bottom:28px;">
              <p style="margin:0;font-size:42px;font-weight:900;letter-spacing:10px;color:#b8860b;">{pin}</p>
            </div>
            <p style="margin:0;font-size:13px;color:#aaa;">
              Si no solicitaste esto, ignora este correo.<br>
              Nadie de {MAIL_FROM_NAME} te pedirá este código.
            </p>
          </td>
        </tr>
        <tr>
          <td style="background:#f7f5f2;padding:16px 32px;text-align:center;border-top:1px solid #e8e4de;">
            <p style="margin:0;font-size:12px;color:#aaa;">© {MAIL_FROM_NAME} · Correo automático, no respondas.</p>
          </td>
        </tr>
      </table>
    </td></tr>
  </table>
</body>
</html>"""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = asunto
        msg["From"]    = f"{MAIL_FROM_NAME} <{MAIL_USERNAME}>"
        msg["To"]      = destinatario
        msg.attach(MIMEText(html, "html", "utf-8"))
        with smtplib.SMTP(MAIL_SERVER, MAIL_PORT, timeout=10) as server:
            server.ehlo()
            server.starttls()
            server.login(MAIL_USERNAME, MAIL_PASSWORD)
            server.sendmail(MAIL_USERNAME, destinatario, msg.as_string())
        logger.info(f"PIN enviado a {destinatario}")
        return True
    except Exception as e:
        logger.error(f"Error enviando correo a {destinatario}: {e}")
        return False
