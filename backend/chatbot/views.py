from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.conf import settings
from .models import ChatLog
from .gemini_bot import get_gemini_chat_response
from .serializers import ChatLogSerializer
import io
from django.http import FileResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch


# ---------------------------
#  Chatbot API View
# ---------------------------

class ChatbotView(APIView):
    """Handles user chat requests and returns AI-generated responses."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        message = request.data.get("message", "").strip()

        if not message:
            return Response({"error": "Message cannot be empty."}, status=400)

        try:
            # Build conversation history for the chat model
            chat_history_logs = ChatLog.objects.filter(user=user).order_by("created_at")[:10]
            history = []
            for log in chat_history_logs:
                history.append({"role": "user", "parts": [log.message]})
                history.append({"role": "model", "parts": [log.response]})

            # Get response from Gemini's chat feature
            bot_reply = get_gemini_chat_response(message, history)

        except Exception as e:
            print(f"⚠️ Chatbot View Error: {e}")
            bot_reply = "⚠️ An unexpected error occurred in the chatbot view."

        # Save to database
        chat = ChatLog.objects.create(
            user=user,
            role=getattr(user, "role", ""),
            message=message,
            response=bot_reply
        )

        return Response({
            "id": chat.id,
            "response": bot_reply
        })


class ChatHistoryListView(APIView):
    """
    Returns a list of all chat logs for the currently authenticated user.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Return a list of all chat messages for the current user.
        """
        user = request.user
        chat_history = ChatLog.objects.filter(user=user).order_by('created_at')
        serializer = ChatLogSerializer(chat_history, many=True)
        return Response(serializer.data)


class DownloadChatPDFView(APIView):
    """
    Generates and serves a PDF of the user's chat history.
    This endpoint is protected by standard JWT authentication.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        chat_logs = ChatLog.objects.filter(user=user).order_by('created_at')

        # Create a file-like buffer to receive PDF data.
        buffer = io.BytesIO()

        # Create the PDF object, using the buffer as its "file."
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        # Set up initial coordinates
        y = height - inch
        x = inch
        line_height = 14

        # Draw text
        p.setFont("Helvetica-Bold", 16)
        p.drawString(x, y, f"Chat History for {user.username}")
        y -= inch

        p.setFont("Helvetica", 10)
        for log in chat_logs:
            # Check if there is enough space for the next entry, otherwise create a new page
            if y < inch:
                p.showPage()
                p.setFont("Helvetica", 10)
                y = height - inch

            timestamp = log.created_at.strftime("%Y-%m-%d %H:%M:%S")
            p.setFont("Helvetica-Bold", 10)
            p.drawString(x, y, f"You ({timestamp}):")
            y -= line_height
            
            p.setFont("Helvetica", 10)
            p.drawString(x + 10, y, log.message)
            y -= inch * 0.25

            p.setFont("Helvetica-Bold", 10)
            p.drawString(x, y, "Bot:")
            y -= line_height

            p.setFont("Helvetica-Oblique", 10)
            p.drawString(x + 10, y, log.response)
            y -= inch * 0.5

        # Close the PDF object cleanly, and we're done.
        p.showPage()
        p.save()

        # FileResponse sets the Content-Disposition header so that browsers
        # present the option to save the file.
        buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename=f'chat_history_{user.username}.pdf')


class ClearChatHistoryView(APIView):
    """
    Deletes all chat history for the currently authenticated user.
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        """
        Handle DELETE request to clear chat history.
        """
        user = request.user
        ChatLog.objects.filter(user=user).delete()
        return Response({"message": "Chat history cleared successfully."}, status=204)
