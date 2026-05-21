import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

EMAIL_CONFIG = {
    "enabled": True,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "graeboy20@gmail.com",
    "sender_password": "ivwmovaozstvweec",
    "recipient_email": "graeboy20@gmail.com"
}

def send_test():
    try:
        subject = "🦉 SentinelFlow Test - Email Working!"
        body = f"Test email from SentinelFlow at {datetime.now()}"
        
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = EMAIL_CONFIG['recipient_email']
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        print("📧 Sending test email to graeboy20@gmail.com...")
        
        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
        server.send_message(msg)
        server.quit()
        
        print("✅ TEST EMAIL SENT! Check graeboy20@gmail.com inbox")
        return True
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "="*50)
    print("SentinelFlow Email Test")
    print("="*50)
    send_test()
    print("="*50)
