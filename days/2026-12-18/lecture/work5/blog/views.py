from django.shortcuts import render
from .models import Post

# Create your views here.

"""
# render 함수: HTML 템플릿에 데이터를 결합해 렌더링(화면 구현) 
"""

def index(request):
    # Post 테이블의 모든 데이터 조회 (SQL: select * from table)
    posts = Post.objects.all()

    return render(
        request,
        'blog/index.html',
        {
            'posts': posts
        }
    )