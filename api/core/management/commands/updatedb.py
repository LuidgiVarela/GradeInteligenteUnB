from __future__ import annotations

import json
from datetime import datetime
from urllib.request import urlopen

from django.core.management.base import BaseCommand
from django.db import transaction

from core.data_sources.sample_dataset import SAMPLE_DATASET
from core.data_sources.sigaa import SigaaClient
from core.data_sources.sigaa_browser import SigaaBrowserClient
from core.models import ClassOffering, Discipline, Professor, ScheduleSlot


class Command(BaseCommand):
    help = "Atualiza base de disciplinas/turmas da UnB."

    def add_arguments(self, parser):
        parser.add_argument("-a", "--all", action="store_true", help="Atualiza todas as ofertas.")
        parser.add_argument("--year", type=int, default=datetime.now().year, help="Ano da consulta (ex: 2026).")
        parser.add_argument("--period", type=int, default=1, help="Periodo letivo (1-4).")
        parser.add_argument(
            "--source",
            choices=["sigaa", "sigaa-browser", "json-url", "sample"],
            default="sigaa",
            help="Fonte de dados para importacao.",
        )
        parser.add_argument(
            "--source-url",
            default="",
            help="URL JSON com o schema de importacao (quando source=json-url).",
        )
        parser.add_argument(
            "--max-departments",
            type=int,
            default=None,
            help="Limita departamentos no scraper SIGAA (debug).",
        )
        parser.add_argument(
            "--no-fallback",
            action="store_true",
            help="Nao usa fallback sample quando fonte principal falhar.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if not options.get("all", False):
            self.stdout.write(self.style.WARNING("Use `manage.py updatedb -a` para atualizar a base."))
            return

        source = options["source"]
        year = options["year"]
        period = options["period"]
        source_url = options["source_url"]
        max_departments = options["max_departments"]
        allow_fallback = not options["no_fallback"]

        self.stdout.write(
            f"Iniciando atualizacao (source={source}, year={year}, period={period}, max_departments={max_departments})"
        )

        dataset = None
        source_used = source

        try:
            dataset = self._load_dataset(
                source=source,
                year=year,
                period=period,
                source_url=source_url,
                max_departments=max_departments,
            )
        except Exception as exc:
            if not allow_fallback or source == "sample":
                raise
            self.stdout.write(self.style.WARNING(f"Falha na fonte {source}: {exc}"))
            self.stdout.write(self.style.WARNING("Aplicando fallback para fonte sample."))
            dataset = SAMPLE_DATASET
            source_used = "sample(fallback)"

        if not dataset:
            raise RuntimeError("Nenhum dado retornado pela fonte de importacao.")

        stats = self._replace_database(dataset)
        self.stdout.write(
            self.style.SUCCESS(
                "Atualizacao concluida com sucesso. "
                f"source={source_used} disciplines={stats['disciplines']} "
                f"classes={stats['classes']} slots={stats['slots']}"
            )
        )

        if source_used.startswith("sample"):
            self.stdout.write(
                self.style.WARNING(
                    "Atencao: dados de exemplo. Para dados reais, use source=sigaa "
                    "ou source=json-url com export real da UnB."
                )
            )

    def _load_dataset(
        self,
        source: str,
        year: int,
        period: int,
        source_url: str,
        max_departments: int | None,
    ):
        if source == "sample":
            return SAMPLE_DATASET

        if source == "json-url":
            if not source_url:
                raise RuntimeError("--source-url e obrigatorio quando source=json-url.")
            self.stdout.write(f"Baixando JSON de: {source_url}")
            with urlopen(source_url, timeout=45) as response:
                data = json.loads(response.read().decode("utf-8"))
            return self._normalize_json_dataset(data)

        if source == "sigaa":
            client = SigaaClient()
            # SIGAA currently expects empty `inputNivel` for this public listing endpoint.
            return client.fetch_dataset(year=year, period=period, level="", max_departments=max_departments)

        if source == "sigaa-browser":
            client = SigaaBrowserClient()
            return client.fetch_dataset(year=year, period=period, max_departments=max_departments)

        raise RuntimeError(f"Fonte desconhecida: {source}")

    def _normalize_json_dataset(self, raw_data):
        if not isinstance(raw_data, list):
            raise RuntimeError("JSON de importacao deve ser uma lista de disciplinas.")

        normalized = []
        for item in raw_data:
            discipline = item.get("discipline", {})
            classes = item.get("classes", [])
            normalized_classes = []
            for class_item in classes:
                normalized_slots = []
                for slot in class_item.get("slots", []):
                    normalized_slots.append(
                        {
                            "day_of_week": int(slot["day_of_week"]),
                            "start_time": self._coerce_time(slot["start_time"]),
                            "end_time": self._coerce_time(slot["end_time"]),
                        }
                    )
                normalized_classes.append(
                    {
                        "code": str(class_item.get("code", "UNDEF")),
                        "term": str(class_item.get("term", "")),
                        "professor": class_item.get("professor"),
                        "slots": normalized_slots,
                    }
                )

            normalized.append(
                {
                    "discipline": {
                        "code": str(discipline["code"]),
                        "name": str(discipline.get("name", discipline["code"])),
                        "department": str(discipline.get("department", "")),
                    },
                    "classes": normalized_classes,
                }
            )

        return normalized

    def _coerce_time(self, value):
        if hasattr(value, "hour"):
            return value
        value = str(value)
        if len(value) == 5:
            value = f"{value}:00"
        return datetime.strptime(value, "%H:%M:%S").time()

    def _replace_database(self, dataset):
        ScheduleSlot.objects.all().delete()
        ClassOffering.objects.all().delete()
        Discipline.objects.all().delete()

        discipline_count = 0
        class_count = 0
        slot_count = 0

        for item in dataset:
            discipline_data = item["discipline"]
            discipline = Discipline.objects.create(
                code=discipline_data["code"],
                name=discipline_data["name"],
                department=discipline_data.get("department", ""),
            )
            discipline_count += 1

            for class_data in item.get("classes", []):
                professor = None
                professor_name = class_data.get("professor")
                if professor_name:
                    professor, _ = Professor.objects.get_or_create(name=professor_name)

                class_obj = ClassOffering.objects.create(
                    discipline=discipline,
                    code=str(class_data.get("code", "UNDEF")),
                    term=str(class_data.get("term", "")),
                    professor=professor,
                )
                class_count += 1

                slots_to_create = []
                for slot in class_data.get("slots", []):
                    slots_to_create.append(
                        ScheduleSlot(
                            class_offering=class_obj,
                            day_of_week=int(slot["day_of_week"]),
                            start_time=self._coerce_time(slot["start_time"]),
                            end_time=self._coerce_time(slot["end_time"]),
                        )
                    )
                ScheduleSlot.objects.bulk_create(slots_to_create)
                slot_count += len(slots_to_create)

        return {
            "disciplines": discipline_count,
            "classes": class_count,
            "slots": slot_count,
        }
