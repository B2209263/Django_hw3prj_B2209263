"""處理 BMI Web 介面與 API 的各種 View 函式。"""

import json  # 用於解析前端傳來的 JSON 資料
from decimal import Decimal, ROUND_HALF_UP  # 用 Decimal 做精準小數運算
from django.shortcuts import render, redirect, get_object_or_404  # 常用輔助函式
from django.views.decorators.http import require_http_methods  # 限制 HTTP 方法
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt  # CSRF 相關裝飾器
from django.http import JsonResponse, HttpResponseBadRequest  # 回傳 JSON 或 400 錯誤
from django.core.paginator import Paginator  # 分頁工具
from django.contrib.auth.decorators import login_required  # 強制登入裝飾器
from django.contrib.auth.forms import UserCreationForm  # 內建註冊表單
from django.contrib import messages  # 提示訊息框架

from .models import BMIRecord  # BMI 資料模型
from .serializers import BMICalcSerializer  # REST API 用的序列化與驗證類別
from .forms import BMIRecordForm  # ModelForm 表單


def home(request):
    """首頁：顯示簡單介紹或導引到計算與管理頁面。"""
    return render(request, 'home.html')


def register(request):
    """會員註冊。"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '帳號建立成功，請登入！')
            return redirect('bmi_mgt:login')  # 註冊成功後導向登入頁面
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required  # 未登入者會被導向登入頁面
@ensure_csrf_cookie 
def calc_bmi_page(request):
    """顯示計算 BMI 的頁面，並確保瀏覽器有 CSRF Cookie。"""
    return render(request, 'calc_bmi.html')


@login_required  # 未登入者會被導向登入頁面
def manage_records(request):
    """管理 BMI 紀錄的頁面，含資料表與分頁功能。"""
    # 確保使用者「只能看到自己建立的紀錄」
    records_qs = BMIRecord.objects.filter(user=request.user)
    
    paginator = Paginator(records_qs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(
        request,
        'manage.html',
        {'records': page_obj.object_list, 'page_obj': page_obj}  # 👈 這裡要用 {} 包起來
    )


@login_required
@require_http_methods(["POST"]) 
def delete_record(request, pk: int):
    """刪除指定主鍵 pk 的 BMI 紀錄。只允許 POST 請求。"""
    rec = get_object_or_404(BMIRecord, pk=pk, user=request.user)
    rec.delete()
    return redirect('bmi_mgt:manage')


@login_required
def record_create(request):
    """利用 Django ModelForm 進行資料驗證與網頁端新增紀錄。"""
    if request.method == 'POST':
        form = BMIRecordForm(request.POST)
        if form.is_valid():
            rec = form.save(commit=False)  # 先不進資料庫
            rec.user = request.user        # 自動綁定當前登入的使用者
            
            # 自動計算 BMI 值
            height_m = rec.height_cm / Decimal(100)
            rec.bmi_value = (rec.weight_kg / (height_m * height_m)).quantize(
                Decimal('0.01'),
                rounding=ROUND_HALF_UP,
            )
            rec.save()
            messages.success(request, '紀錄新增成功！')
            return redirect('bmi_mgt:manage')
    else:
        form = BMIRecordForm()
    return render(request, 'bmi_mgt/record_form.html', {'form': form})


@csrf_exempt 
@require_http_methods(["POST"]) 
def api_calc_bmi(request):
    """計算 BMI 的 API 端點（已移除登入限制以利 Postman 測試 JSON 輸出）。"""
    
    # 允許未登入的使用者（例如 Postman 測試）將紀錄設為 None
    current_user = request.user if request.user.is_authenticated else None

    try:
        data = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return HttpResponseBadRequest('Invalid JSON')

    serializer = BMICalcSerializer(data=data)
    if not serializer.is_valid():
        return JsonResponse({'errors': serializer.errors}, status=400)

    height_cm = Decimal(serializer.validated_data['height_cm'])
    weight_kg = Decimal(serializer.validated_data['weight_kg'])
    height_m = height_cm / Decimal(100)
    bmi = (weight_kg / (height_m * height_m)).quantize(
        Decimal('0.01'),
        rounding=ROUND_HALF_UP,
    )

    # 建立紀錄，帶入當前使用者（可為 None）
    rec = BMIRecord.objects.create(
        user=current_user,
        height_cm=height_cm,
        weight_kg=weight_kg,
        bmi_value=bmi,
    )

    return JsonResponse(
        {
            'bmi': float(bmi),  
            'measured_at': rec.measured_at.isoformat(),
            'height_cm': float(height_cm),
            'weight_kg': float(weight_kg),
            'id': rec.id,
        },
        status=201,
    )