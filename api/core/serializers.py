from rest_framework import serializers

from .models import ClassOffering, Discipline, ScheduleSlot


class DisciplineSerializer(serializers.ModelSerializer):
    classes_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Discipline
        fields = ["id", "code", "name", "department", "classes_count"]


class ScheduleSlotSerializer(serializers.ModelSerializer):
    day_label = serializers.SerializerMethodField()

    class Meta:
        model = ScheduleSlot
        fields = ["id", "day_of_week", "day_label", "start_time", "end_time"]

    def get_day_label(self, obj: ScheduleSlot) -> str:
        return obj.get_day_of_week_display()


class ClassOfferingSerializer(serializers.ModelSerializer):
    professor = serializers.CharField(source="professor.name", default=None)
    discipline_code = serializers.CharField(source="discipline.code", read_only=True)
    discipline_name = serializers.CharField(source="discipline.name", read_only=True)
    slots = ScheduleSlotSerializer(many=True, read_only=True)

    class Meta:
        model = ClassOffering
        fields = [
            "id",
            "code",
            "term",
            "discipline_code",
            "discipline_name",
            "professor",
            "slots",
        ]


class ConflictSlotInputSerializer(serializers.Serializer):
    day_of_week = serializers.IntegerField(min_value=1, max_value=6)
    start_time = serializers.TimeField()
    end_time = serializers.TimeField()


class ConflictClassInputSerializer(serializers.Serializer):
    class_id = serializers.IntegerField(required=False)
    discipline_code = serializers.CharField(required=False, allow_blank=True)
    class_code = serializers.CharField(required=False, allow_blank=True)
    slots = ConflictSlotInputSerializer(many=True)


class ConflictCheckSerializer(serializers.Serializer):
    selected_classes = ConflictClassInputSerializer(many=True)
    candidate_class = ConflictClassInputSerializer()

    def validate(self, attrs):
        candidate_slots = attrs["candidate_class"]["slots"]
        if not candidate_slots:
            raise serializers.ValidationError("candidate_class precisa ter ao menos um horario.")
        return attrs
