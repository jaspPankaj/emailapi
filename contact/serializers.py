from rest_framework import serializers

class ContactSerializer(serializers.Serializer):
    name    = serializers.CharField(max_length=100, error_messages={
        'blank': 'Name cannot be empty.',
        'max_length': 'Name is too long (max 100 characters).'
    })
    email   = serializers.EmailField(error_messages={
        'blank': 'Email cannot be empty.',
        'invalid': 'Enter a valid email address.'
    })
    subject = serializers.CharField(
        max_length=200,
        required=False,
        default='New Contact Form Submission'
    )
    message = serializers.CharField(max_length=2000, error_messages={
        'blank': 'Message cannot be empty.',
        'max_length': 'Message is too long (max 2000 characters).'
    })