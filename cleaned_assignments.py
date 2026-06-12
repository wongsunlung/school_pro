import os
import django
import pandas as pd

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'school_project.settings')
django.setup()

from core.models import Teacher, ClassName, Course, TeachingAssignment


def generate_mock_excel():