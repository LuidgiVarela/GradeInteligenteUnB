from django.urls import path

from .views import (
    DisciplineClassesView,
    DisciplineListView,
    HealthView,
    ScheduleConflictCheckView,
)

urlpatterns = [
    path("health", HealthView.as_view(), name="health"),
    path("disciplines", DisciplineListView.as_view(), name="disciplines-list"),
    path("disciplines/<int:discipline_id>/classes", DisciplineClassesView.as_view(), name="discipline-classes"),
    path("schedule/check-conflicts", ScheduleConflictCheckView.as_view(), name="schedule-check-conflicts"),
]