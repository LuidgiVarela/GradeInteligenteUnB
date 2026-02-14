from django.contrib import admin

from .models import ClassOffering, Discipline, Professor, ScheduleSlot


class ScheduleSlotInline(admin.TabularInline):
    model = ScheduleSlot
    extra = 0


@admin.register(Discipline)
class DisciplineAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "department")
    search_fields = ("code", "name", "department")


@admin.register(Professor)
class ProfessorAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(ClassOffering)
class ClassOfferingAdmin(admin.ModelAdmin):
    list_display = ("discipline", "code", "term", "professor")
    list_filter = ("term",)
    search_fields = ("discipline__code", "discipline__name", "code", "professor__name")
    inlines = [ScheduleSlotInline]