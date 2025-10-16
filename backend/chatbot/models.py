from django.db import models
from django.conf import settings
from rest_framework import serializers

class ChatLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=50, blank=True, null=True)
    message = models.TextField()
    response = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.message[:50]}"

class ChatLogSerializer(serializers.ModelSerializer):
    """
    Serializer for the ChatLog model.
    """
    class Meta:
        model = ChatLog
        fields = ['id', 'role', 'message', 'response', 'created_at']
        read_only_fields = ['id', 'created_at', 'user', 'role']
