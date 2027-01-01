# 고객 응대 RAG 챗봇 이미지 — chroma_db/ 는 로컬에서 build_vectordb.py 로 만든 뒤 함께 복사한다
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 패키지 먼저 (코드만 바뀌면 이 층은 캐시를 다시 씀)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
# 운영용 WSGI 서버 (runserver 는 개발용)
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--timeout", "120"]
