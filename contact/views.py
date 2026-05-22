from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.mail import send_mail
from django.conf import settings
from .serializers import ContactSerializer


class ContactView(APIView):

    def get(self, request):
        # Health check — visit the URL in browser to confirm API is alive
        return Response({
            "status": "ok",
            "message": "Email API is running. POST to this endpoint to send an email."
        })

    def post(self, request):
        serializer = ContactSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "errors": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data

        # ── Plain text email body ────────────────────────
        text_body = f"""
You received a new message from your portfolio contact form.

───────────────────────────
Name:    {data['name']}
Email:   {data['email']}
Subject: {data['subject']}
───────────────────────────

{data['message']}

───────────────────────────
Reply directly to: {data['email']}
        """.strip()

        # ── HTML email body (looks nice in inbox) ────────
        html_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 24px; border: 1px solid #e0e0e0; border-radius: 8px;">
            <h2 style="color: #333;">New Contact Form Message</h2>
            <table style="width:100%; border-collapse: collapse;">
                <tr><td style="padding: 8px; color: #666; width: 80px;"><b>Name</b></td><td style="padding: 8px;">{data['name']}</td></tr>
                <tr style="background:#f9f9f9;"><td style="padding: 8px; color: #666;"><b>Email</b></td><td style="padding: 8px;"><a href="mailto:{data['email']}">{data['email']}</a></td></tr>
                <tr><td style="padding: 8px; color: #666;"><b>Subject</b></td><td style="padding: 8px;">{data['subject']}</td></tr>
            </table>
            <div style="margin-top: 16px; padding: 16px; background: #f4f4f4; border-radius: 6px;">
                <p style="margin: 0; white-space: pre-wrap;">{data['message']}</p>
            </div>
            <p style="margin-top: 16px; color: #999; font-size: 12px;">Sent via your portfolio contact form API</p>
        </div>
        """

        try:
            send_mail(
                subject=f"[Portfolio] {data['subject']} — from {data['name']}",
                message=text_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.RECIPIENT_EMAIL],
                html_message=html_body,
                fail_silently=False,
            )

            # Auto-reply to the sender
            auto_reply = f"""
Hi {data['name']},

Thanks for reaching out! I received your message and will get back to you within 24–48 hours.

Your message:
"{data['message']}"

Best regards
            """.strip()

            send_mail(
                subject="Thanks for reaching out!",
                message=auto_reply,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[data['email']],
                fail_silently=True,   # don't crash if auto-reply fails
            )

            return Response(
                {
                    "success": True,
                    "message": "Your message was sent successfully!"
                },
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response(
                {
                    "success": False,
                    "message": "Failed to send email. Please try again later."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )