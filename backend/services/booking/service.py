import os
import re
# import stmplib
# from email.message import EmailMessage

from services.booking.booking_db import save_booking
from config import CONFIRMATION_EMAIL_TEMPLATE

# booking requires a person enterning their email / telegram account/ phone number to book an appointment. This service is responsible for sending the booking information to the user via email / telegram / sms. booking info like time date  consideing users timezone - letting them know the timezone & choose the timezone [not everyone is deligent in timezones] / session type [which sort of dental operation?+ a free form feild to add notes] 

# def confirm_booking(booking_info: dict, platform: str = "email"):
#     """
#     Confirm the booking by sending the booking information to the user via email, telegram, or SMS.
    
#     Args:
#         booking_info (dict): A dictionary containing booking details such as:
#             - email (str): User's email address
#             - name (str): User's name
#             - telegram (str): User's Telegram username or ID
#             - phone (str): User's phone number
#             - time (str): Booking time in user's timezone
#             - date (str): Booking date in user's timezone
#             - session_type (str): Type of dental operation
#             - notes (str): Additional notes provided by the user
#     """
#     if platform == "email":
#         confirm_via_email(booking_info)
#     elif platform == "telegram":
#         confirm_via_telegram(booking_info)
#     elif platform == "sms":
#         confirm_via_sms(booking_info)
#     else:
#         raise ValueError(f"Unsupported confirmation platform: {platform}")

# def confirm_via_email(booking_info: dict):
#     # Generate the email body using the confirmation template
#     email_body = COFIRMATION_EMAIL_TEMPLATE.format(**booking_info)

#     # Send the email confirmation if the user provided an email address 
#     if booking_info.get("email", None):
#         sender_email = os.getenv("SENDER_EMAIL")
#         email_credentials = os.getenv("EMAIL_CREDINTIALS")
#         recipient_email = booking_info["email"]

#         # Validate email addresses using a simple regex pattern
#         pattern = r"[^@]+@[^@]+\.[^@]+"

#         if not re.match(pattern, recipient_email):
#             raise ValueError(f"Invalid email address: {recipient_email}")
        
#         if not re.match(pattern, sender_email):
#             raise ValueError(f"Invalid sender email address. Contact the administrator.")

#         if not sender_email or not email_credentials:
#             raise ValueError("Email sender credentials are not set in environment variables.")

#         # Create the email message
#         msg = EmailMessage()
#         msg.set_content(email_body, subtype='html')
#         msg['Subject'] = "Booking Confirmation - Bright Smile Dental Center"
#         msg['From'] = sender_email
#         msg['To'] = recipient_email

#         # Send the email using SMTP
#         try:
#             with stmplib.SMTP('smtp.gmail.com', 587) as server:
#                 server.starttls()
#                 server.login(sender_email, email_credentials)
#                 server.send_message(msg)
#         except Exception as e:
#             raise RuntimeError(f"Failed to send email: {str(e)}")

# def confirm_via_telegram(booking_info: dict):
#     pass

# def confirm_via_sms(booking_info: dict):
#     pass

def reserve_appointment(booking_info: dict, platform: str = "email"):
    """
    Book an appointment by saving the booking information to the database and confirming the booking.
    
    Args:
        booking_info (dict): A dictionary containing booking details such as:
            - email (str): User's email address
            - name (str): User's name
            - telegram (str): User's Telegram username or ID
            - phone (str): User's phone number
            - time (str): Booking time in user's timezone
            - date (str): Booking date in user's timezone
            - session_type (str): Type of dental operation
            - notes (str): Additional notes provided by the user
    """
    # Save the booking information to the database and change the status of the slot to "booked"
    save_booking(booking_info)
    
    # Confirm the booking by sending the booking information to the user
    # confirm_booking(booking_info, platform)






