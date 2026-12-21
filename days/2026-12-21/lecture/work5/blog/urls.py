from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    # 사용자가 'http:127.0.0.1/blog/' 작성 시 무엇을 어떻게 보여줄 것인가? 
    # blog 주소에 적합한 HTML 문서가 존재
    # HTML 문서: 포스트(게시글) 목록 표시
    # 포스트(게시글) -> 데이터베이스에 저장
    # 사용자: 'http://127.0.0.1:8000/blog/' 작성 -> views.py 파일 -> index 함수 실행
    # 사용자: 'http://127.0.0.1:8000/blog/' 작성 -> views.py 파일 -> PostList 클래스 실행
    path('', views.PostList.as_view()),  
    path('<int:pk>/', views.PostDetail.as_view()),  
    # path('<int:pk>/', views.single_post_page),
]
