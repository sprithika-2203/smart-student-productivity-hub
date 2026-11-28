from django.contrib import admin
from .models import Task, StudySession, Note
# Register your models here.

admin.site.register(Task)
admin.site.register(StudySession)
admin.site.register(Note)