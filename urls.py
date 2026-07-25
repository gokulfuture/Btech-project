"""
URL configuration for dashcam project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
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
from django.urls import path
from myapp.views import *
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("",index,name="index"),
    path("login/",login,name="login"),
    path("register/",register,name="register"),
    path("register_user/",register_user,name="register_user"),
    path("login_user/",login_user,name="login_user"),
    path("capture/",capture,name="capture"),
    path("start_capture/",start_capture,name="start_capture"),
    path('search/',search,name='search'),
    path('search_videos_by_location/',search_videos_by_location,name='search_videos_by_location'),
    path('index_d/',index_d,name='index_d'),
    path('managedata/',managedata,name='managedata'),
    path('delete_video/<int:video_id>/', delete_video, name='delete_video'),
    path('delete_video_from_blockchain/',delete_video_from_blockchain,name='delete_video_from_blockchain'),
    path('user_list/', user_list, name='user_list'),
    path('delete_user/<int:user_id>/',delete_user, name='delete_user'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
