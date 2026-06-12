from django.shortcuts import render, redirect
from django.contrib.auth import logout as auth_logout  # 🚀 引入登出功能
from django.contrib.auth.decorators import login_required  # 🚀 引入強制登入限制
from .models import Teacher, TeachingAssignment

# 🚀 只要沒登入的人點進首頁，Django 會自動將他攔截，並跳轉到登入頁面
@login_required
def teacher_schedule(request):
    current_user = request.user
    teachers = Teacher.objects.all().order_by('name')
    
    # 🚀 【核心權限控制邏輯】
    if current_user.is_superuser:
        # 情況 A：如果是主任（管理員），維持原本看全校所有人的權限
        selected_teacher_id = request.GET.get('teacher_id')
        if not selected_teacher_id and teachers.exists():
            selected_teacher_id = teachers.first().id
    else:
        # 情況 B：如果是普通老師登入，利用一對一關係強制撈出「他自己」在 Teacher 表的 ID，鎖死選單
        try:
            selected_teacher_id = current_user.teacher.id
        except Teacher.DoesNotExist:
            # 防呆：如果這個帳號在後台忘記綁定任何老師，就強制不秀任何課表
            selected_teacher_id = None

    days_info = [
        {'num': 1, 'name': '一'}, {'num': 2, 'name': '二'},
        {'num': 3, 'name': '三'}, {'num': 4, 'name': '四'}, {'num': 5, 'name': '五'}
    ]
    periods = list(range(1, 9))
    schedule_matrix = {p: {d['num']: None for d in days_info} for p in periods}
    
    selected_teacher = None
    if selected_teacher_id:
        try:
            selected_teacher = Teacher.objects.get(id=selected_teacher_id)
            assignments = TeachingAssignment.objects.filter(teacher_id=selected_teacher_id).select_related('course', 'class_c')
            
            for assign in assignments:
                d_num = ((assign.id * 3) % 5) + 1
                p_num = ((assign.id * 7) % 8) + 1
                
                placed = False
                for step in range(40):
                    check_p = ((p_num - 1 + step) % 8) + 1
                    check_d = ((d_num - 1 + (p_num - 1 + step) // 8) % 5) + 1
                    if schedule_matrix[check_p][check_d] is None:
                        schedule_matrix[check_p][check_d] = {
                            'course_name': assign.course.title,
                            'class_name': assign.class_c.name
                        }
                        placed = True
                        break
        except (Teacher.DoesNotExist, ValueError):
            pass

    formatted_table = []
    for p in periods:
        row_cells = []
        for d in days_info:
            row_cells.append({
                'day_num': d['num'], 'day_name': d['name'], 'period': p,
                'data': schedule_matrix[p][d['num']]
            })
        formatted_table.append({'period': p, 'cells': row_cells})

    context = {
        'teachers': teachers,
        'selected_teacher': selected_teacher,
        'days_info': days_info,
        'formatted_table': formatted_table,
        'is_admin': current_user.is_superuser,  # 🚀 傳給前端：控制下拉選單要不要顯示
    }
    return render(request, 'core/schedule.html', context)


# 🚀 額外新增：處理登出的快速通道
# def logout_view(request):
#     auth_logout(request)
#     return redirect('/')  # 登出後自動跳回首頁（會觸發重新登入）
