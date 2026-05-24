import resend
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .serializers import ContactSerializer


class ContactView(APIView):

    def get(self, request):
        # Health check
        return Response({
            "status": "ok",
            "message": "Email API is live. POST to this endpoint to send a message."
        })

    def post(self, request):
        serializer = ContactSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {"success": False, "errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data
        resend.api_key = settings.RESEND_API_KEY

        html_body = f"""
        <div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;
                    padding:24px;border:1px solid #e0e0e0;border-radius:8px;">
            <h2 style="color:#333;margin-top:0;">📬 New Contact Form Message</h2>
            <table style="width:100%;border-collapse:collapse;">
                <tr>
                    <td style="padding:10px;color:#666;width:80px;
                               border-bottom:1px solid #f0f0f0;"><b>Name</b></td>
                    <td style="padding:10px;border-bottom:1px solid #f0f0f0;">
                        {data['name']}
                    </td>
                </tr>
                <tr style="background:#fafafa;">
                    <td style="padding:10px;color:#666;border-bottom:1px solid #f0f0f0;">
                        <b>Email</b>
                    </td>
                    <td style="padding:10px;border-bottom:1px solid #f0f0f0;">
                        <a href="mailto:{data['email']}" style="color:#0066cc;">
                            {data['email']}
                        </a>
                    </td>
                </tr>
                <tr>
                    <td style="padding:10px;color:#666;border-bottom:1px solid #f0f0f0;">
                        <b>Subject</b>
                    </td>
                    <td style="padding:10px;border-bottom:1px solid #f0f0f0;">
                        {data['subject']}
                    </td>
                </tr>
            </table>
            <div style="margin-top:16px;padding:16px;background:#f4f4f4;border-radius:6px;">
                <p style="margin:0;color:#333;line-height:1.6;white-space:pre-wrap;">
                    {data['message']}
                </p>
            </div>
            <p style="margin-top:20px;color:#999;font-size:12px;">
                Sent via your Portfolio Contact API •
                Reply directly to
                <a href="mailto:{data['email']}" style="color:#999;">
                    {data['email']}
                </a>
            </p>
        </div>
        """

        auto_reply_html = f"""
        <div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;padding:24px;">
            <h2 style="color:#333;">Hi {data['name']}! 👋</h2>
            <p style="color:#555;line-height:1.6;">
                Thanks for reaching out! I've received your message and will
                get back to you within <b>24–48 hours</b>.
            </p>
            <div style="margin:20px 0;padding:16px;background:#f4f4f4;
                        border-left:4px solid #0066cc;border-radius:4px;">
                <p style="margin:0;color:#666;font-style:italic;">
                    Your message: "{data['message']}"
                </p>
            </div>
            <p style="color:#555;">Best regards 🙏</p>
        </div>
        """

        try:
            # Email to YOU (the portfolio owner)
            resend.Emails.send({
                "from": "Portfolio Contact <onboarding@resend.dev>",
                "to": [settings.RECIPIENT_EMAIL],
                "reply_to": data['email'],
                "subject": f"[Portfolio] {data['subject']} — from {data['name']}",
                "html": html_body,
            })

            # Auto-reply to the SENDER
            resend.Emails.send({
                "from": "Portfolio Contact <onboarding@resend.dev>",
                "to": [data['email']],
                "subject": "Thanks for reaching out!",
                "html": auto_reply_html,
            })

            return Response(
                {"success": True, "message": "Your message was sent successfully!"},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response(
                {"success": False, "message": "Failed to send. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )