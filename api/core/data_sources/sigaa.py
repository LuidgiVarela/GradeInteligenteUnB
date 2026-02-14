from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import time
from html import unescape
from typing import Any

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


SIGAA_TURMAS_URL = "https://sigaa.unb.br/sigaa/public/turmas/listar.jsf"
SIGAA_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "3600",
    "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:52.0) Gecko/20100101 Firefox/52.0",
}

DAY_MAP = {
    2: 1,  # segunda
    3: 2,  # terca
    4: 3,  # quarta
    5: 4,  # quinta
    6: 5,  # sexta
    7: 6,  # sabado
}

SHIFT_PERIODS = {
    "M": {
        1: (time(8, 0), time(8, 55)),
        2: (time(8, 55), time(9, 50)),
        3: (time(10, 0), time(10, 55)),
        4: (time(10, 55), time(11, 50)),
        5: (time(12, 0), time(12, 55)),
        6: (time(12, 55), time(13, 50)),
    },
    "T": {
        1: (time(14, 0), time(14, 55)),
        2: (time(14, 55), time(15, 50)),
        3: (time(16, 0), time(16, 55)),
        4: (time(16, 55), time(17, 50)),
        5: (time(18, 0), time(18, 55)),
        6: (time(18, 55), time(19, 50)),
    },
    "N": {
        1: (time(19, 0), time(19, 50)),
        2: (time(19, 50), time(20, 40)),
        3: (time(20, 50), time(21, 40)),
        4: (time(21, 40), time(22, 30)),
    },
}


@dataclass
class SigaaDepartment:
    code: str
    label: str


class SigaaClient:
    def __init__(self, timeout_seconds: int = 35):
        self.session = requests.Session()
        retry = Retry(connect=3, backoff_factor=0.5)
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.timeout_seconds = timeout_seconds

    def fetch_dataset(
        self,
        year: int,
        period: int,
        level: str = "",
        max_departments: int | None = None,
    ) -> list[dict[str, Any]]:
        initial_html = self._get_initial_page_html()
        view_state = self._extract_view_state(initial_html)
        submit_name = self._extract_submit_name(initial_html)
        departments = self._extract_departments(initial_html)

        if max_departments is not None:
            departments = departments[:max_departments]

        aggregated: dict[str, dict[str, Any]] = {}
        successful_departments = 0

        for department in departments:
            page = self._submit_department_search(
                level=level,
                department_code=department.code,
                year=year,
                period=period,
                view_state=view_state,
                submit_name=submit_name,
            )

            if self._looks_like_invalid_state(page):
                continue

            classes = self._parse_classes_from_results(page, str(year), int(period), department.label)
            if classes:
                successful_departments += 1

            for class_item in classes:
                discipline_code = class_item["discipline"]["code"]
                existing = aggregated.get(discipline_code)
                if not existing:
                    aggregated[discipline_code] = class_item
                    continue
                existing["classes"].extend(class_item["classes"])

        if not aggregated:
            raise RuntimeError(
                "Nao foi possivel extrair dados do SIGAA automaticamente. "
                "O SIGAA retornou pagina invalida para as consultas deste ambiente."
            )

        dataset = list(aggregated.values())
        for item in dataset:
            dedup = {(c["code"], c.get("term", "")): c for c in item["classes"]}
            item["classes"] = list(dedup.values())

        if successful_departments == 0:
            raise RuntimeError("Consulta SIGAA sem departamentos processados com sucesso.")

        return dataset

    def _get_initial_page_html(self) -> str:
        response = self.session.get(SIGAA_TURMAS_URL, headers=SIGAA_HEADERS, timeout=self.timeout_seconds)
        response.raise_for_status()
        return response.text

    def _extract_view_state(self, html: str) -> str:
        match = re.search(r'name="javax.faces.ViewState"[^>]*value="([^"]+)"', html)
        if not match:
            raise RuntimeError("Nao foi possivel extrair javax.faces.ViewState.")
        return match.group(1)

    def _extract_submit_name(self, html: str) -> str:
        match = re.search(r'type="submit"\s+name="([^"]+)"\s+value="Buscar"', html)
        if not match:
            raise RuntimeError("Nao foi possivel extrair botao de busca do SIGAA.")
        return match.group(1)

    def _extract_departments(self, html: str) -> list[SigaaDepartment]:
        soup = BeautifulSoup(html, "html.parser")
        select = soup.find("select", attrs={"name": "formTurma:inputDepto"})
        if not select:
            raise RuntimeError("Nao foi possivel extrair lista de departamentos do SIGAA.")

        departments: list[SigaaDepartment] = []
        for option in select.find_all("option"):
            value = (option.get("value") or "").strip()
            label = unescape(option.get_text(" ", strip=True))
            if not value or value == "0":
                continue
            departments.append(SigaaDepartment(code=value, label=label))
        return departments

    def _submit_department_search(
        self,
        level: str,
        department_code: str,
        year: int,
        period: int,
        view_state: str,
        submit_name: str,
    ) -> str:
        payload = {
            "formTurma": "formTurma",
            "formTurma:inputNivel": level,
            "formTurma:inputDepto": department_code,
            "formTurma:inputAno": str(year),
            "formTurma:inputPeriodo": str(period),
            submit_name: "Buscar",
            "javax.faces.ViewState": view_state,
        }

        response = self.session.post(
            SIGAA_TURMAS_URL,
            headers=SIGAA_HEADERS,
            data=payload,
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        return response.text

    def _looks_like_invalid_state(self, html: str) -> bool:
        return "nao est\u00E1 mais ativa" in html or "n\u00E3o est\u00E1 mais ativa" in html

    def _parse_classes_from_results(
        self,
        html: str,
        year: str,
        period: int,
        department_label: str,
    ) -> list[dict[str, Any]]:
        soup = BeautifulSoup(html, "html.parser")
        table = soup.find("table", class_="listagem")
        if not table:
            return []

        results: dict[str, dict[str, Any]] = {}
        current_code = ""
        current_name = ""

        for row in table.find_all("tr"):
            title = row.find("span", attrs={"class": "tituloDisciplina"})
            if title:
                title_text = self._normalize_text(title.get_text(" ", strip=True)).strip("- ")
                current_code, current_name = self._extract_code_and_name_from_title(title_text)
                continue

            classes = row.get("class", [])
            if "linhaPar" not in classes and "linhaImpar" not in classes:
                continue

            cells = row.find_all("td")
            if len(cells) < 4 or not current_code:
                continue

            class_code = self._normalize_text(cells[0].get_text(" ", strip=True))
            schedule_raw = self._normalize_text(cells[3].get_text(" ", strip=True))
            teacher_cell = row.find("td", attrs={"class": "nome"})
            teachers = self._extract_teachers(teacher_cell.get_text(" ", strip=True) if teacher_cell else "")
            professor = teachers[0] if teachers else None
            slots = self._parse_schedule_slots(schedule_raw)

            discipline_item = results.setdefault(
                current_code,
                {
                    "discipline": {
                        "code": current_code,
                        "name": current_name or current_code,
                        "department": department_label,
                    },
                    "classes": [],
                },
            )

            discipline_item["classes"].append(
                {
                    "code": class_code or "UNDEF",
                    "term": f"{year}.{period}",
                    "professor": professor,
                    "slots": slots,
                }
            )

        return list(results.values())

    def _extract_code_and_name_from_title(self, raw_text: str) -> tuple[str, str]:
        if " - " in raw_text:
            code, name = raw_text.split(" - ", 1)
            return code.strip(), name.strip()
        return self._extract_discipline_code_and_name(raw_text)

    def _extract_discipline_code_and_name(self, raw_text: str) -> tuple[str, str]:
        code_match = re.search(r"\b([A-Z]{3,5}\d{4,6})\b", raw_text)
        if not code_match:
            return "", raw_text

        code = code_match.group(1)
        name = raw_text.replace(code, "").strip(" -")
        return code, name

    def _extract_teachers(self, raw_text: str) -> list[str]:
        if not raw_text:
            return []
        teachers: list[str] = []
        for chunk in raw_text.split(")"):
            cleaned = self._normalize_text(chunk)
            if "(" in cleaned:
                teachers.append(cleaned.split("(", 1)[0].strip())
        if not teachers:
            cleaned = self._normalize_text(raw_text)
            if cleaned:
                teachers.append(cleaned)
        return teachers

    def _parse_schedule_slots(self, raw_text: str) -> list[dict[str, Any]]:
        if not raw_text:
            return []

        direct_slots = self._parse_explicit_time_ranges(raw_text)
        compact_slots = self._parse_compact_sigaa_codes(raw_text)
        merged = direct_slots + compact_slots
        if not merged:
            return []

        dedup: dict[tuple[int, time, time], dict[str, Any]] = {}
        for slot in merged:
            key = (slot["day_of_week"], slot["start_time"], slot["end_time"])
            dedup[key] = slot
        return list(dedup.values())

    def _parse_explicit_time_ranges(self, raw_text: str) -> list[dict[str, Any]]:
        day_names = {
            "SEG": 1,
            "TER": 2,
            "QUA": 3,
            "QUI": 4,
            "SEX": 5,
            "SAB": 6,
        }
        pattern = re.compile(r"(SEG|TER|QUA|QUI|SEX|SAB)[A-Z]*\s*(\d{2}:\d{2})\s*(?:-|A)\s*(\d{2}:\d{2})")
        slots: list[dict[str, Any]] = []

        for day, start, end in pattern.findall(raw_text.upper()):
            slots.append(
                {
                    "day_of_week": day_names[day],
                    "start_time": self._parse_hhmm(start),
                    "end_time": self._parse_hhmm(end),
                }
            )
        return slots

    def _parse_compact_sigaa_codes(self, raw_text: str) -> list[dict[str, Any]]:
        slots: list[dict[str, Any]] = []
        pattern = re.compile(r"([2-7]+)([MTN])([1-6]{1,6})")

        for day_digits_text, shift, periods_text in pattern.findall(raw_text.upper()):
            period_numbers = sorted({int(char) for char in periods_text})
            day_numbers = sorted({int(char) for char in day_digits_text})
            for day_num in day_numbers:
                day_of_week = DAY_MAP.get(day_num)
                if not day_of_week:
                    continue
                for block in self._group_consecutive(period_numbers):
                    start_period = block[0]
                    end_period = block[-1]
                    mapping = SHIFT_PERIODS.get(shift)
                    if not mapping or start_period not in mapping or end_period not in mapping:
                        continue
                    start_time = mapping[start_period][0]
                    end_time = mapping[end_period][1]
                    slots.append(
                        {
                            "day_of_week": day_of_week,
                            "start_time": start_time,
                            "end_time": end_time,
                        }
                    )

        return slots

    def _group_consecutive(self, values: list[int]) -> list[list[int]]:
        if not values:
            return []

        groups: list[list[int]] = [[values[0]]]
        for value in values[1:]:
            if value == groups[-1][-1] + 1:
                groups[-1].append(value)
            else:
                groups.append([value])
        return groups

    def _parse_hhmm(self, hhmm: str) -> time:
        hh, mm = hhmm.split(":")
        return time(int(hh), int(mm))

    def _normalize_text(self, text: str) -> str:
        return re.sub(r"\s+", " ", unescape(text or "")).strip()
