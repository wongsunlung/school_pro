from django.db import models
from django.contrib.auth.models import User # 引入 Django 內建的用戶帳號系統

class Teacher(models.Model):
    # 建立一對一關聯。null=True 確保你原本完美的 20 筆舊資料不會報錯
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="對應登入帳號")
    name = models.CharField(max_length=100, unique=True, verbose_name="老師姓名")
    
    def __str__(self):
        return self.name

class ClassName(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="班級名稱")
    def __str__(self):
        return self.name

class Course(models.Model):
    title = models.CharField(max_length=100, unique=True, verbose_name="課程名稱")
    def __str__(self):
        return self.title

class TeachingAssignment(models.Model):
    """多對多中介關係表：精準綁定 老師-班級-課程 的三方關係"""
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    class_c = models.ForeignKey(ClassName, on_delete=models.CASCADE) 
    course  = models.ForeignKey(Course, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('teacher', 'class_c', 'course') 

    def __str__(self):
        return f"{self.teacher.name} -> {self.class_c.name} ({self.course.title})"
