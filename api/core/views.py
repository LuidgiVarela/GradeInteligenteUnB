from datetime import time

from django.db.models import Count, Prefetch, Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ClassOffering, Discipline, ScheduleSlot
from .serializers import (
    ClassOfferingSerializer,
    ConflictCheckSerializer,
    DisciplineSerializer,
)


class HealthView(APIView):
    def get(self, request):
        return Response({"status": "ok", "service": "api"})


class DisciplineListView(APIView):
    def get(self, request):
        search = request.query_params.get("search", "").strip()
        queryset = Discipline.objects.annotate(classes_count=Count("classes", distinct=True))

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(code__icontains=search)
                | Q(department__icontains=search)
            )

        queryset = queryset.order_by("code")[:50]
        serializer = DisciplineSerializer(queryset, many=True)
        return Response(serializer.data)


class DisciplineClassesView(APIView):
    def get(self, request, discipline_id: int):
        classes_qs = (
            ClassOffering.objects.filter(discipline_id=discipline_id)
            .select_related("discipline", "professor")
            .prefetch_related(Prefetch("slots", queryset=ScheduleSlot.objects.order_by("day_of_week", "start_time")))
            .order_by("code")
        )

        serializer = ClassOfferingSerializer(classes_qs, many=True)
        return Response(serializer.data)


class ScheduleConflictCheckView(APIView):
    def post(self, request):
        serializer = ConflictCheckSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payload = serializer.validated_data
        candidate = payload["candidate_class"]
        selected = payload["selected_classes"]

        conflicts = []
        for selected_class in selected:
            for selected_slot in selected_class["slots"]:
                for candidate_slot in candidate["slots"]:
                    if selected_slot["day_of_week"] != candidate_slot["day_of_week"]:
                        continue
                    if _overlaps(
                        selected_slot["start_time"],
                        selected_slot["end_time"],
                        candidate_slot["start_time"],
                        candidate_slot["end_time"],
                    ):
                        conflicts.append(
                            {
                                "selected_class_id": selected_class.get("class_id"),
                                "selected_discipline_code": selected_class.get("discipline_code", ""),
                                "selected_class_code": selected_class.get("class_code", ""),
                                "day_of_week": selected_slot["day_of_week"],
                                "selected_start_time": selected_slot["start_time"],
                                "selected_end_time": selected_slot["end_time"],
                                "candidate_start_time": candidate_slot["start_time"],
                                "candidate_end_time": candidate_slot["end_time"],
                            }
                        )

        return Response(
            {
                "has_conflict": len(conflicts) > 0,
                "conflicts": conflicts,
            },
            status=status.HTTP_200_OK,
        )


def _overlaps(start_a: time, end_a: time, start_b: time, end_b: time) -> bool:
    return start_a < end_b and start_b < end_a