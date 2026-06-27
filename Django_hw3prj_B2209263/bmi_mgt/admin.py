from django.contrib import admin
from .models import BMIRecord

# 自訂 Admin 後台顯示介面
class BMIRecordAdmin(admin.ModelAdmin):
    # 列表顯示的欄位（包含使用者、身高、體重、BMI 與時間）
    list_display = ('user', 'height_cm', 'weight_kg', 'bmi_value', 'measured_at')
    
    # 側邊欄過濾器（可以依照使用者或時間來篩選）
    list_filter = ('user', 'measured_at')
    
    # 上方的搜尋框（設定可以用使用者的帳號來搜尋紀錄）
    search_fields = ('user__username',) 

# 將模型與自訂介面註冊到系統中
admin.site.register(BMIRecord, BMIRecordAdmin)