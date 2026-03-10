from ..config import settings
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class NotificationService:
    def send_email(self, rec_email: str, subject: str, body: str, html_body: str = None):
        """Send email with optional HTML formatting"""
        if not settings.SMTP_USER or settings.SMTP_USER == "test@example.com":
            print(f"DEBUG: Mock Email to {rec_email}: [{subject}] -> {body}")
            return
        
        try:
            msg = MIMEMultipart('alternative')
            msg['From'] = settings.SMTP_USER
            msg['To'] = rec_email
            msg['Subject'] = subject
            
            # Add plain text version
            msg.attach(MIMEText(body, 'plain'))
            
            # Add HTML version if provided
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))

            server = smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT)
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            print(f"✅ Email sent successfully to {rec_email}")
        except Exception as e:
            print(f"ERROR: Failed to send email to {rec_email}: {e}")

    def send_sms(self, user_phone: str, message: str):
        # Mock SMS service
        print(f"DEBUG: Mock SMS to {user_phone}: {message}")

    def send_whatsapp(self, user_phone: str, message: str):
        # Simulated WhatsApp Sender
        print("\n" + "="*50)
        print(f"📦 WHATSAPP NOTIFICATION ENGINE")
        print(f"To: {user_phone}")
        print(f"Message: {message}")
        print("="*50 + "\n")

    def send_push(self, user_id: str, title: str, message: str):
        # Simulated Push Notification Sender
        print("\n" + "*"*50)
        print(f"🔔 PUSH NOTIFICATION SENT")
        print(f"To User: {user_id}")
        print(f"Title: {title}")
        print(f"Message: {message}")
        print("*"*50 + "\n")

    def get_notification_email_template(self, shipment_tracking: str, status: str, 
                                       origin: str, destination: str, current_location: str, 
                                       delivery_time_left: str, message: str, tracking_url: str):
        """Generate professional HTML email template"""
        status_colors = {
            'delivered': '#10b981',
            'out_for_delivery': '#f97316',
            'in_transit': '#3b82f6',
            'picked_up': '#8b5cf6',
            'delayed': '#ef4444',
            'pending': '#6b7280'
        }
        
        color = status_colors.get(status.lower(), '#3b82f6')
        
        html_body = f"""
        <html>
            <head>
                <style>
                    body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, {color}, {color}dd); color: white; padding: 30px; border-radius: 8px 8px 0 0; text-align: center; }}
                    .header h1 {{ margin: 0; font-size: 28px; }}
                    .header p {{ margin: 5px 0 0 0; font-size: 14px; opacity: 0.9; }}
                    .content {{ background: #f9fafb; padding: 30px; border-radius: 0 0 8px 8px; }}
                    .status-badge {{ display: inline-block; background: {color}; color: white; padding: 8px 16px; border-radius: 20px; font-weight: bold; margin: 15px 0; text-transform: capitalize; }}
                    .info-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 20px 0; }}
                    .info-box {{ background: white; padding: 15px; border-radius: 6px; border-left: 4px solid {color}; }}
                    .info-label {{ font-size: 12px; color: #6b7280; text-transform: uppercase; font-weight: bold; letter-spacing: 0.5px; }}
                    .info-value {{ font-size: 16px; font-weight: bold; color: #111; margin-top: 5px; }}
                    .message {{ background: white; padding: 20px; border-radius: 6px; margin: 20px 0; border-left: 4px solid {color}; }}
                    .message p {{ margin: 0; font-size: 14px; color: #555; white-space: pre-wrap; }}
                    .action-button {{ display: inline-block; background: {color}; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; margin: 20px 0; }}
                    .footer {{ text-align: center; font-size: 12px; color: #999; margin-top: 30px; padding-top: 20px; border-top: 1px solid #e5e7eb; }}
                    .emoji {{ font-size: 20px; margin-right: 10px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1><span class="emoji">📦</span>Shipment Update</h1>
                        <p>Tracking: {shipment_tracking}</p>
                    </div>
                    
                    <div class="content">
                        <div class="status-badge">{status.replace('_', ' ')}</div>
                        
                        <div class="info-grid">
                            <div class="info-box">
                                <div class="info-label">📍 Current Location</div>
                                <div class="info-value">{current_location}</div>
                            </div>
                            <div class="info-box">
                                <div class="info-label">⏱️ Delivery Time</div>
                                <div class="info-value">{delivery_time_left}</div>
                            </div>
                            <div class="info-box">
                                <div class="info-label">📤 Origin</div>
                                <div class="info-value">{origin}</div>
                            </div>
                            <div class="info-box">
                                <div class="info-label">📥 Destination</div>
                                <div class="info-value">{destination}</div>
                            </div>
                        </div>
                        
                        <div class="message">
                            <p>{message}</p>
                        </div>
                        
                        <center>
                            <a href="{tracking_url}" class="action-button">View Live Tracking</a>
                        </center>
                    </div>
                    
                    <div class="footer">
                        <p>This is an automated notification from TrackPort Logistics Intelligence System.</p>
                        <p>© 2026 TrackPort. All rights reserved.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        return html_body
