from django.shortcuts import render

# Create your views here.
# 대문 페이지 렌더링 함수 정의
def landing(request):
    return render(
        request=request,
        template_name='single_pages/landing.html'
    )

# 자기소개 페이지 레더링 함수 정의
def about_me(request):
    return render(
        request=request,
        template_name='single_pages/about_me.html'
        )