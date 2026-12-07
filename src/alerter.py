import email.message
import logging
import os
import smtplib

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


def send_alert(alerts):
    email_user = os.environ.get("EMAIL")
    email_pass = os.environ.get("PASS")
    email_to = os.environ.get("EMAIL_TO")
    missing = [
        name
        for name, value in (
            ("EMAIL", email_user),
            ("PASS", email_pass),
            ("EMAIL_TO", email_to),
        )
        if not value
    ]
    if missing:
        raise RuntimeError(
            "Variáveis de ambiente ausentes para enviar o alerta: "
            + ", ".join(missing)
            + ". Configure-as no ambiente ou no arquivo .env."
        )

    lines = []
    for _, row in alerts.iterrows():
        emoji = "🔴" if row["variacao_pct"] < 0 else "🟢"
        lines.append(
            f"{emoji} {row['ticker']}: R$ {row['preco']:.2f} "
            f"({row['variacao_pct']:+.2f}%)"
        )

    email_body = (
        "Alerta B3!\n\nAções com variação acima de 5%:\n\n" + "\n".join(lines)
    )

    msg = email.message.EmailMessage()
    msg["Subject"] = "Variacao"
    msg["From"] = email_user
    msg["To"] = email_to
    msg.set_content(email_body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(email_user, email_pass)
        server.send_message(msg)
    logger.info("Alerta enviado para %s com %d ação(ões).", email_to, len(lines))


def verify_variation(df):
    alerts = df[df["variacao_pct"].abs() > 5]
    if not alerts.empty:
        send_alert(alerts)
