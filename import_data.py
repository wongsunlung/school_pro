import os
import django
import pandas as pd

# ==========================================
# 隱形外掛：啟動 Django 的外部連線機制
# ==========================================
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'school_project.settings')
django.setup()

# 💡 核心安全規矩：必須在 django.setup() 之後才能 import 模型
from core.models import Teacher, ClassName, Course, TeachingAssignment

# ==========================================
# 動作一：建立模擬檔案 (包含 4 個分頁的 Excel)
# ==========================================
def generate_mock_excel():
    teachers = ["張老師", "陳老師", "李老師", "王老師", "林老師"]
    classes = [f"{i}年{j}班" for i in range(1, 3) for j in range(1, 6)] # 雙迴圈生成10個班級
    courses = ["中文", "英文", "數學", "物理", "化學", "歷史"]
    
    # 教務處排課邏輯：精準實現 1個老師教 2班 + 2課，且 6門課全部錯開覆蓋
    assignments = [
        {"teacher": "張老師", "class1": "1年1班", "class2": "1年2班", "course1": "中文", "course2": "英文"},
        {"teacher": "陳老師", "class1": "1年3班", "class2": "1年4班", "course1": "數學", "course2": "物理"},
        {"teacher": "李老師", "class1": "1年5班", "class2": "2年1班", "course1": "化學", "course2": "歷史"},
        {"teacher": "王老師", "class1": "2年2班", "class2": "2年3班", "course1": "中文", "course2": "數學"},
        {"teacher": "林老師", "class1": "2年4班", "class2": "2年5班", "course1": "英文", "course2": "物理"},
    ]

    with pd.ExcelWriter("mock_data.xlsx") as writer:
        pd.DataFrame({"老師姓名": teachers}).to_excel(writer, sheet_name="Teachers", index=False)
        pd.DataFrame({"班級名稱": classes}).to_excel(writer, sheet_name="Classes", index=False)
        pd.DataFrame({"課程名稱": courses}).to_excel(writer, sheet_name="Courses", index=False)
        pd.DataFrame(assignments).to_excel(writer, sheet_name="Assignments", index=False)
    print("✅ 動作一成功：已在根目錄生成 mock_data.xlsx 檔案！")

# ==========================================
# 動作二：讀取 Excel、做空值把關、並利用巢狀迴圈攤平關聯
# ==========================================
def clean_and_flatten_data():
    t_df = pd.read_excel("mock_data.xlsx", sheet_name="Teachers")
    cl_df = pd.read_excel("mock_data.xlsx", sheet_name="Classes")
    co_df = pd.read_excel("mock_data.xlsx", sheet_name="Courses")
    a_df = pd.read_excel("mock_data.xlsx", sheet_name="Assignments")

    # 去除字串前後看不見的空格、剔除空值、確保資料不重複
    t_list = t_df.iloc[:, 0].astype(str).str.strip().dropna().unique().tolist()
    cl_list = cl_df.iloc[:, 0].astype(str).str.strip().dropna().unique().tolist()
    co_list = co_df.iloc[:, 0].astype(str).str.strip().dropna().unique().tolist()

    cleaned_assignments = []
    # .iterrows() 逐行巡邏 Excel 
    for index, row in a_df.iterrows():
        # 安全檢查防線：運用 pd.isna 檢查有沒有欄位漏填，防止髒資料衝進 PostgreSQL
        if pd.isna(row["class1"]) or pd.isna(row["course1"]):
            raise ValueError(f"錯誤：第 {index} 行的指派資料不完整！")

        teacher = str(row["teacher"]).strip()
        t_classes = [str(row["class1"]).strip(), str(row["class2"]).strip()]
        
        # 💡 核心精妙處：動態抓取當前老師負責的 2 門課袋子
        t_courses = [str(row["course1"]).strip(), str(row["course2"]).strip()]

        # 哥哥 c 迴圈跑 2 次，弟弟 co 迴圈盲目跑 2 次。2 * 2 = 4 次排列組合。
        for c in t_classes:
            for co in t_courses:
                cleaned_assignments.append({
                    "teacher": teacher,
                    "class_name": c,
                    "course_title": co
                })
    
    print("🧼 動作二成功：資料已清洗，並利用雙重迴圈完美攤平成 20 筆關聯數據！")
    return {"teachers": t_list, "classes": cl_list, "courses": co_list, "assignments": cleaned_assignments}

# ==========================================
# 動作三：將資料搬運至 PostgreSQL (主流程)
# ==========================================
def main():
    # 1. 執行動作一產生檔案
    generate_mock_excel()
    
    # 2. 執行動作二獲得清洗後的資料字典
    cleaned_data = clean_and_flatten_data()
    
    print("⏳ 動作三開始：正在將資料寫入 PostgreSQL 資料庫中...")
    
    # 運用 get_or_create 安全建立 5 位老師，並填入「快捷鍵袋子 (Map)」
    teacher_map = {}
    for t_name in cleaned_data["teachers"]:
        teacher_obj, _ = Teacher.objects.get_or_create(name=t_name)
        teacher_map[t_name] = teacher_obj # 儲存賦值：把帶有 ID 的物件存入以名字為標籤的格子

    # 安全建立 10 個班級，並填入快捷鍵袋子
    class_map = {}
    for c_name in cleaned_data["classes"]:
        class_obj, _ = ClassName.objects.get_or_create(name=c_name)
        class_map[c_name] = class_obj

    # 安全建立 6 門課程，並填入快捷鍵袋子
    course_map = {}
    for co_title in cleaned_data["courses"]:
        course_obj, _ = Course.objects.get_or_create(title=co_title)
        course_map[co_title] = course_obj

    # 巡邏 20 筆排課關聯，用袋子把字串兌換成資料庫物件，寫入 PostgreSQL 中介表
    for assign in cleaned_data["assignments"]:
        TeachingAssignment.objects.get_or_create(
            teacher = teacher_map[assign["teacher"]],
            class_c = class_map[assign["class_name"]], # 對齊 models.py 的 class_c 欄位
            course  = course_map[assign["course_title"]]
        )

    print("🎉 成功！5位老師、10個班級、6門課，共 20 筆教學資料已完美同步至 PostgreSQL！")

if __name__ == "__main__":
    main()
