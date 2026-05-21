#!/usr/bin/env python3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Import config
try:
    from email_config import EMAIL_CONFIG
    print("✅ Email configuration loaded")
    print(f"   Sender: {EMAIL_CONFIG['sender_email']}")
    print(f"   Recipient: {EMAIL_CONFIG['recipient_email']}")
except Exception as e:
    print(f"❌ Failed to load config: {e}")
    exit(1)

def send_test_email():
    try:
        subject = "🦉 SentinelFlow Test - Email Working!"
        
        body = f"""
╔══════════════════════════════════════════════════════════╗
║         SENTINELFLOW TEST ALERT                         ║
║         Powered by Grae-X Labs                          ║
╚══════════════════════════════════════════════════════════╝

✅ Email configuration is working!

Test Details:
=============
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
From: {EMAIL_CONFIG['sender_email']}
To: {EMAIL_CONFIG['recipient_email']}

Your SentinelFlow security platform is now ready to send alerts!

Next Steps:
===========
1. Run a full security scan
2. Critical vulnerabilities will trigger email alerts
3. Check your dashboard for real-time updates

---
Grae-X Labs | SentinelFlow Enterprise Security
"""
        
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = EMAIL_CONFIG['recipient_email']
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        print("\n📧 Sending test email...")
        
        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
        server.send_message(msg)
        server.quit()
        
        print("\n✅ TEST EMAIL SENT SUCCESSFULLY!")
        print("   Please check your Gmail inbox (and spam folder)")
        return True
        
    except Exception as e:
        print(f"\n❌ Failed to send email: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure the app password has no spaces")
        print("2. Verify 2FA is enabled on your Google account")
        print("3. Check that the email address is correct")
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🦉 SentinelFlow Email Test")
    print("="*60)
    
    send_test_email()
    
    print("\n" + "="*60)
