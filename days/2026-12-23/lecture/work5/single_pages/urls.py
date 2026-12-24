from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    # 사용자가 'http:127.0.0.1:8000/' 작성 시 무엇을 어떻게 보여줄 것인가? 
    # 사용자가 'http:127.0.0.1:8000/about_me/' 작성 시 무엇을 어떻게 보여줄 것인가? 
    # 해당 주소에 적합한 HTML 문서가 존재
    # HTML 문서: 대문 페이지, 자기 소개 표시    
    # 사용자: 'http://127.0.0.1:8000/' 작성 -> views.py 파일 -> 함수 실행
    # 사용자: 'http://127.0.0.1:8000/about_me/' 작성 -> views.py 파일 -> 함수 실행
    path('about_me/', views.about_me),
    path('', views.landing),
]
