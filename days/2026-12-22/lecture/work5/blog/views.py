from django.shortcuts import render
from .models import Post
from django.views.generic import ListView, DetailView

# Create your views here.

"""
# render 함수: HTML 템플릿에 데이터를 결합해 렌더링(화면 구현) 
"""
# def index(request):
#     # Post 테이블의 모든 데이터 조회 (SQL: select * from table)
#     posts = Post.objects.all().order_by('-pk')

#     return render(
#         request=request,
#         template_name='blog/index.html',
#         context={
#                     'posts': posts
#                 }
#     )

class PostList(ListView):
    model = Post
    # 연결되는 html 파일의 이름: 클래스 이름 -> 소문자+'_' -> post_list.html -> 자동 인식 
    # template_name='blog/index.html'
    ordering = '-pk'
    
 # def single_post_page(request,pk):
#     # Post 테이블의 데이터 중 조건에 맞는 단 하나의 데이터만 반환 (SQL: select * from table where)
#         post = Post.objects.all().get(pk=pk)
    
#         return render(
#             request=request,
#             template_name='blog/single_post_page.html',
#             context={
#                         'post': post
#                     }
#         )

# 사용자가 작성한 url의 마지막 행 번호(pk) -> 데이터베이스(테이블) -> 해당 데이터 추출
class PostDetail(DetailView):
    model = Post