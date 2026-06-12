from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # 🚀 核心改動 A：把專案首頁 (空字串) 直接設定為登入頁面
    path('', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    
    # 🚀 核心改動 B：把原本看課表的視圖，挪到一個乾淨的獨立網址 '/schedule/' 下
    path('schedule/', views.teacher_schedule, name='teacher_schedule'),
    
    # 登出路徑：登出後一樣自動跳回首頁（也就是登入畫面）
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
]
