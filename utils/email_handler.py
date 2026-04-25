# 📧 EMAIL HANDLER - Send scale reports via email
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import json
from datetime import datetime
import tempfile
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from config import AppConfig

class EmailHandler:
    """Handle email configuration and sending for scale reports"""
    
    def __init__(self):
        self.config_file = os.path.join(AppConfig.DATA_FOLDER, "email_config.json")
        self.email_config = self.load_config()
    
    def load_config(self):
        """Load email configuration from file"""
        default_config = {
            'enabled': False,
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'sender_email': '',
            'sender_password': '',
            'receiver_email': '',
            'subject_prefix': 'Scale Report: ',
            'email_body': 'Please find attached the scale weighment report.',
            'use_tls': True,
            'send_on_save': True
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    for key, value in default_config.items():
                        if key not in config:
                            config[key] = value
                    return config
            else:
                # Create file with default config
                os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
                with open(self.config_file, 'w', encoding='utf-8') as f:
                    json.dump(default_config, f, indent=4)
                return default_config
        except Exception as e:
            print(f"Email config load error: {e}")
            return default_config
    
    def save_config(self, config_data):
        """Save email configuration"""
        try:
            self.email_config.update(config_data)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.email_config, f, indent=4)
            return True
        except Exception as e:
            print(f"Email config save error: {e}")
            return False
    
    def get_config(self):
        """Get current email configuration"""
        return self.email_config.copy()
    
    def create_scale_pdf(self, scale_data, first_weight, second_weight, form_data):
        """Create PDF from scale data for email attachment"""
        try:
            # Create temporary PDF file
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            filename = temp_file.name
            temp_file.close()
            
            # Create PDF document
            doc = SimpleDocTemplate(filename, pagesize=A4)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            
            # Title
            title = Paragraph(f"<b>SCALE WEIGHMENT REPORT</b>", styles['Title'])
            elements.append(title)
            elements.append(Spacer(1, 12))
            
            # Report Info
            info_text = f"""
            <b>Report Details:</b><br/>
            Scale ID: {scale_data.get('id', '---')}<br/>
            Voucher No: {scale_data.get('voucher_number', '---')}<br/>
            Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
            Operator: {scale_data.get('load_operator', '---')}<br/>
            """
            info = Paragraph(info_text, styles['Normal'])
            elements.append(info)
            elements.append(Spacer(1, 12))
            
            # Weights Table
            weights_data = [
                ['Weight Type', 'Value (kg)', 'Time'],
                ['Gross Weight', f"{first_weight if first_weight else '---'}", 
                 scale_data.get('load_time', '---')],
                ['Tare Weight', f"{second_weight if second_weight else '---'}", 
                 scale_data.get('unload_time', '---')],
                ['Net Weight', f"{(first_weight - second_weight) if first_weight and second_weight else '---'}", 
                 '---']
            ]
            
            weights_table = Table(weights_data)
            weights_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
            ]))
            elements.append(weights_table)
            elements.append(Spacer(1, 12))
            
            # Details Table
            details_data = [
                ['Field', 'Value'],
                ['Material Name', form_data.get('material_name', '---')],
                ['Truck Number', form_data.get('truck_number', '---')],
                ['Driver Name', form_data.get('driver_name', '---')],
                ['Seller Name', form_data.get('seller_name', '---')],
                ['Customer Name', form_data.get('customer_name', '---')],
                ['Scale Charge', f"₹{form_data.get('scale_charge', '0')}"],
                ['Price per Kg', f"₹{form_data.get('price_per_kg', '0')}"],
                ['Quantity', f"{form_data.get('quantity', '0')} {form_data.get('quantity_unit', 'kg')}"],
                ['Note', form_data.get('note', 'N/A')]
            ]
            
            details_table = Table(details_data, colWidths=[150, 250])
            details_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
                ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            elements.append(details_table)
            
            # Footer
            elements.append(Spacer(1, 20))
            footer = Paragraph("<i>This is an automatically generated report from Scale Matrix Pro System</i>", 
                             styles['Italic'])
            elements.append(footer)
            
            # Build PDF
            doc.build(elements)
            
            return filename
            
        except Exception as e:
            print(f"PDF creation error: {e}")
            return None
    
    def send_scale_report(self, scale_data, first_weight, second_weight, form_data):
        """Send scale report via email"""
        try:
            if not self.email_config.get('enabled', False):
                print("Email sending is disabled")
                return False, "Email sending is disabled"
            
            # Validate configuration
            required_fields = ['sender_email', 'sender_password', 'receiver_email', 
                             'smtp_server', 'smtp_port']
            for field in required_fields:
                if not self.email_config.get(field):
                    return False, f"Missing email configuration: {field}"
            
            # Create PDF attachment
            pdf_file = self.create_scale_pdf(scale_data, first_weight, second_weight, form_data)
            if not pdf_file:
                return False, "Failed to create PDF report"
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = self.email_config['sender_email']
            msg['To'] = self.email_config['receiver_email']
            
            # Subject with scale info
            subject = self.email_config.get('subject_prefix', 'Scale Report: ')
            truck_no = form_data.get('truck_number', 'Unknown')
            material = form_data.get('material_name', 'Unknown')
            subject += f" Truck {truck_no} - {material}"
            msg['Subject'] = subject
            
            # Email body
            body = self.email_config.get('email_body', 'Please find attached the scale weighment report.')
            body += f"\n\nScale ID: {scale_data.get('id', '---')}"
            body += f"\nTruck Number: {truck_no}"
            body += f"\nMaterial: {material}"
            body += f"\nGross Weight: {first_weight} kg" if first_weight else ""
            body += f"\nTare Weight: {second_weight} kg" if second_weight else ""
            if first_weight and second_weight:
                body += f"\nNet Weight: {first_weight - second_weight} kg"
            body += f"\n\nReport generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach PDF
            with open(pdf_file, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename="Scale_Report_{scale_data.get("id", "unknown")}.pdf"'
                )
                msg.attach(part)
            
            # Send email
            with smtplib.SMTP(self.email_config['smtp_server'], 
                            int(self.email_config['smtp_port'])) as server:
                server.ehlo()
                if self.email_config.get('use_tls', True):
                    server.starttls()
                server.login(self.email_config['sender_email'], 
                           self.email_config['sender_password'])
                server.send_message(msg)
            
            # Clean up temporary file
            try:
                os.unlink(pdf_file)
            except:
                pass
            
            return True, "Email sent successfully"
            
        except smtplib.SMTPAuthenticationError:
            return False, "Email authentication failed. Check email and password."
        except smtplib.SMTPException as e:
            return False, f"SMTP error: {str(e)}"
        except Exception as e:
            return False, f"Email sending error: {str(e)}"