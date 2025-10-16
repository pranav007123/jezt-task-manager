from django.urls import path
from .views import (
    ChatbotView, 
    ChatHistoryListView, 
    DownloadChatPDFView,
    ClearChatHistoryView
)

app_name = "chatbot"

urlpatterns = [
    path("chat/", ChatbotView.as_view(), name="chatbot"),
    path("history/", ChatHistoryListView.as_view(), name="chat_history"),
    path("history/pdf/", DownloadChatPDFView.as_view(), name="download_chat_pdf"),
    path("history/clear/", ClearChatHistoryView.as_view(), name="clear_chat_history"),
]
