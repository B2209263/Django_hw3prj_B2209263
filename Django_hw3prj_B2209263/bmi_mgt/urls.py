"""bmi_mgt 應用的 URL 設定。"""

from django.urls import path
from django.contrib.auth import views as auth_views # <- 新增這行
from . import views

# 設定 URL 反向解析用的命名空間，例如 {% url 'bmi_mgt:home' %}
app_name = 'bmi_mgt'


urlpatterns = [
    # 首頁：顯示說明或導引按鈕
    path('', views.home, name='home'),
    # 計算 BMI 的表單與結果頁面（前端透過 fetch 呼叫 API）
    path('calc/', views.calc_bmi_page, name='calc'),
    # 管理 BMI 紀錄（表格 + 分頁）
    path('manage/', views.manage_records, name='manage'),
    # 刪除單筆紀錄，使用主鍵 pk
    path('records/<int:pk>/delete/', views.delete_record, name='delete'),
    # 提供前端 AJAX 呼叫的 BMI 計算 API（回傳 JSON）
    path('api/calc-bmi/', views.api_calc_bmi, name='api_calc_bmi'),

    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('register/', views.register, name='register'),
]
