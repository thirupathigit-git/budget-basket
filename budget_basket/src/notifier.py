"""
src/notifier.py
Email notification engine for Budget Basket.
Sends Gmail alerts when a product price drops to or below the target.
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from database.db_manager import add_notification


SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587

# Set these as environment variables or in a .env file
SENDER_EMAIL = os.getenv("BB_EMAIL", "budgetbasket.alerts@gmail.com")
SENDER_PASS  = os.getenv("BB_PASS",  "your_app_password_here")


def _build_html(product_name, current_price, target_price, url):
    return f"""
    <html><body style="font-family:Arial,sans-serif;background:#f4f4f4;padding:20px;">
      <div style="background:#fff;padding:24px;border-radius:8px;max-width:540px;margin:auto;
                  box-shadow:0 2px 8px rgba(0,0,0,.1);">
        <h2 style="color:#e53935;">🛒 Budget Basket Price Alert!</h2>
        <p>Great news! The price of <strong>{product_name}</strong> has dropped.</p>
        <table style="width:100%;border-collapse:collapse;margin:16px 0;">
          <tr>
            <td style="padding:8px;background:#f9f9f9;font-weight:bold;">Current Price</td>
            <td style="padding:8px;color:#43a047;font-size:20px;">
              ₹{current_price:,.2f}
            </td>
          </tr>
          <tr>
            <td style="padding:8px;background:#f9f9f9;font-weight:bold;">Your Target</td>
            <td style="padding:8px;color:#1e88e5;">₹{target_price:,.2f}</td>
          </tr>
        </table>
        <a href="{url}" style="display:inline-block;padding:12px 24px;background:#e53935;
           color:#fff;text-decoration:none;border-radius:4px;font-weight:bold;">
          Buy Now →
        </a>
        <p style="margin-top:20px;font-size:12px;color:#888;">
          Sent by Budget Basket · Unsubscribe anytime from your notification settings.
        </p>
      </div>
    </body></html>
    """


def send_price_alert(to_email: str, product_name: str,
                     current_price: float, target_price: float,
                     product_url: str, product_id: str) -> dict:
    """
    Send a price-drop email notification.
    Also records the notification in the database.
    """
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🔔 Price Drop Alert: {product_name} is now ₹{current_price:,.0f}"
        msg["From"]    = SENDER_EMAIL
        msg["To"]      = to_email

        html = _build_html(product_name, current_price, target_price, product_url)
        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASS)
            server.sendmail(SENDER_EMAIL, to_email, msg.as_string())

        add_notification(to_email, product_id, product_name, target_price, current_price)
        return {"success": True, "message": f"Alert sent to {to_email}"}

    except smtplib.SMTPAuthenticationError:
        return {"success": False, "message": "SMTP auth failed. Check BB_EMAIL / BB_PASS env vars."}
    except Exception as exc:
        return {"success": False, "message": str(exc)}


def check_and_notify(products: list) -> list:
    """
    Iterate product list; fire email if current_price <= target_price.
    Returns list of products for which alerts were triggered.
    """
    alerted = []
    for p in products:
        cp = p.get("current_price", 0)
        tp = p.get("target_price", 0)
        email = p.get("notify_email", "")
        if cp and tp and cp <= tp and email:
            result = send_price_alert(
                to_email=email,
                product_name=p["name"],
                current_price=cp,
                target_price=tp,
                product_url=p.get("product_url", ""),
                product_id=p["product_id"]
            )
            if result["success"]:
                alerted.append(p["name"])
    return alerted
