from django import forms
from .models import BMIRecord  # <-- 關鍵在這裡：必須匯入 BMIRecord 而不是 Task

class BMIRecordForm(forms.ModelForm):
    class Meta:
        model = BMIRecord
        # 讓使用者在表單填寫身高與體重即可
        fields = ['height_cm', 'weight_kg']

    # 表單驗證：驗證身高不能為不合理的數字
    def clean_height_cm(self):
        height = self.cleaned_data.get('height_cm')
        if height and height <= 0:
            raise forms.ValidationError("身高必須大於 0 公分！")
        return height

    # 表單驗證：驗證體重不能為不合理的數字
    def clean_weight_kg(self):
        weight = self.cleaned_data.get('weight_kg')
        if weight and weight <= 0:
            raise forms.ValidationError("體重必須大於 0 公斤！")
        return weight