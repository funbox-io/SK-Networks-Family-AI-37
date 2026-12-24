"""
URL configuration for django_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

""" 
# path() 함수 
  1) 기능: 매핑(연결)
  2) 매개변수 -> 첫 번째: 사용자 지정한 주소, 두 번째: 연결 url
# include() 기능
  1) 사용자 요청 url을 개별 앱의 urls.py에게 위임하는 연결함수 
  2) 모든 url을 프로젝트 폴더의 urls.py 한 곳에 몰아넣지 않고 각 앱이 독립적으로 관리하도록 한다.  
"""
  
urlpatterns = [
    path('blog/', include('blog.urls')),
    path('admin/', admin.site.urls),
    path('', include('single_pages.urls')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)