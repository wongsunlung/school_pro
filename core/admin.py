from django.contrib import admin
from .models import Teacher, ClassName, Course, TeachingAssignment

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'user')  # 在清單畫面上顯示 ID、姓名、對應帳號
    fields = ('name', 'user')              # 點進去編輯畫面時，顯示這兩個欄位

@admin.register(TeachingAssignment)
class TeachingAssignmentAdmin(admin.ModelAdmin):
    # 1. 你已經會的：拆解成三個直行
    list_display = ('teacher', 'class_c', 'course')
    
    # 2. 新道具：右側篩選器 (Filter)
    # 主任可以一鍵點擊「1年1班」，畫面瞬間只剩下該班的課表
    list_filter = ('class_c', 'teacher')
    
    # 3. 新道具：頂部搜尋框 (Search)
    # 主任可以直接輸入「中文」或「張老師」來模糊搜尋
    # 注意：因為 teacher 是外鍵，所以要用 teacher__name 指定搜尋老師的名字
    search_fields = ('teacher__name', 'course__title')
    
    # 4. 新道具：預設排序 (Ordering)
    # 讓進來的資料預設先用「班級」排序，班級一樣再用「老師」排序
    ordering = ('class_c', 'teacher')

# 保持其他基礎表格的正常註冊
admin.site.register(ClassName)
admin.site.register(Course)
# admin.site.register(TeachingAssignment)
