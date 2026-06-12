import os
import django
import pandas as pd

# 1. Django 獨立腳本的安全啟動機制
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'school_project.settings') 
django.setup()

from core.models import Teacher, ClassName, Course, TeachingAssignment

def export_all_tables_to_excel():
    print("啟動全資料庫匯出程序...")
    output_filename = "exported_database_backup.xlsx"

    # 2. 呼叫 ExcelWriter 當作多頁總管
    with pd.ExcelWriter(output_filename, engine='openpyxl') as writer:
        
        # --- 第 1 個 Sheet：排課總表 (合併好文字的版本) ---
        assignments = TeachingAssignment.objects.select_related('teacher', 'class_c', 'course').all()
        assign_data = [{
            "排課流水號": a.id,
            "授課老師": a.teacher.name if a.teacher else "未綁定",
            "任教班級": a.class_c.name,
            "課程名稱": a.course.title
        } for a in assignments]
        
        if assign_data:
            pd.DataFrame(assign_data).to_excel(writer, sheet_name='排課總表', index=False)
            print(f"✅ 排課總表已寫入 ({len(assign_data)} 筆)")

        # --- 第 2 個 Sheet：教師名單 ---
        # .values() 可以直接把資料庫欄位轉成字典，非常適合轉 DataFrame
        teachers = Teacher.objects.all().values('id', 'name', 'user_id')
        if teachers:
            pd.DataFrame(list(teachers)).to_excel(writer, sheet_name='教師名單', index=False)
            print(f"✅ 教師名單已寫入 ({len(teachers)} 筆)")

        # --- 第 3 個 Sheet：班級名單 ---
        classes = ClassName.objects.all().values('id', 'name')
        if classes:
            pd.DataFrame(list(classes)).to_excel(writer, sheet_name='班級名單', index=False)
            print(f"✅ 班級名單已寫入 ({len(classes)} 筆)")

        # --- 第 4 個 Sheet：課程名單 ---
        courses = Course.objects.all().values('id', 'title')
        if courses:
            pd.DataFrame(list(courses)).to_excel(writer, sheet_name='課程名單', index=False)
            print(f"✅ 課程名單已寫入 ({len(courses)} 筆)")

    # 離開 with 區塊時，ExcelWriter 會自動幫我們把檔案存檔並關閉
    print(f"🎉 匯出任務完成！檔案已儲存為：{output_filename}")

if __name__ == "__main__":
    export_all_tables_to_excel()