"""views.py 는 요청 / 응답만 중계한다 — 검색 · 추론은 agent.py (LangGraph)"""
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .agent import ask


def index(request):
    return render(request, "chatbot/index.html")


@require_POST
def chat(request):
    try:
        question = (json.loads(request.body or b"{}").get("question") or "").strip()
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON 형식이 아닙니다."}, status=400)
    if not question:
        return JsonResponse({"error": "질문을 입력하세요."}, status=400)
    result = ask(question)                       # LangGraph : 검색 → 답변 생성
    return JsonResponse({"answer": result["answer"], "sources": result["docs"]})
