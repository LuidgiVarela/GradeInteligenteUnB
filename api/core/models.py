from django.db import models


class Discipline(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=255)
    department = models.CharField(max_length=120, blank=True)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Professor(models.Model):
    name = models.CharField(max_length=255, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class ClassOffering(models.Model):
    discipline = models.ForeignKey(Discipline, on_delete=models.CASCADE, related_name="classes")
    code = models.CharField(max_length=20)
    professor = models.ForeignKey(
        Professor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="classes",
    )
    term = models.CharField(max_length=20, blank=True)

    class Meta:
        ordering = ["discipline__code", "code"]
        unique_together = ("discipline", "code", "term")

    def __str__(self) -> str:
        return f"{self.discipline.code} - Turma {self.code}"


class ScheduleSlot(models.Model):
    DAY_CHOICES = [
        (1, "Segunda"),
        (2, "Terca"),
        (3, "Quarta"),
        (4, "Quinta"),
        (5, "Sexta"),
        (6, "Sabado"),
    ]

    class_offering = models.ForeignKey(ClassOffering, on_delete=models.CASCADE, related_name="slots")
    day_of_week = models.PositiveSmallIntegerField(choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        ordering = ["day_of_week", "start_time"]

    def __str__(self) -> str:
        return f"{self.class_offering} - {self.day_of_week} {self.start_time}-{self.end_time}"
