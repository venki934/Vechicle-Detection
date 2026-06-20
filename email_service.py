from email.message import EmailMessage
import smtplib

def send_alert_email(receiver_email, vehicle_number, image_path):

    try:
        sender_email = "venkitesh934@gmail.com"
        app_password = "Ivap934@Venki"

        msg = EmailMessage()

        msg["Subject"] = f"Helmet Violation Alert - {vehicle_number}"
        msg["From"] = sender_email
        msg["To"] = receiver_email

        msg.set_content(f"""
Traffic Violation Detected

Vehicle Number: {vehicle_number}
Violation: No Helmet

Evidence attached.
""")

        with open(image_path, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="image",
                subtype="jpeg",
                filename="evidence.jpg"
            )

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)

        return True

    except Exception as e:
        print("EMAIL ERROR:", e)
        return False