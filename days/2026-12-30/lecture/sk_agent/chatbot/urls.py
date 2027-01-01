from django.urls import path

from . import views

app_name = "chatbot"

urlpatterns = [
    path("", views.index, name="index"),          # 채팅 화면
    path("chat/", views.chat, name="chat"),       # 질문 → 답변 (JSON)
]
