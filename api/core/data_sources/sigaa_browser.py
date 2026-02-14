from __future__ import annotations

from typing import Any

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

from .sigaa import SIGAA_TURMAS_URL, SigaaClient


class SigaaBrowserClient:
    def __init__(self, timeout_ms: int = 30000):
        self.timeout_ms = timeout_ms
        self._parser = SigaaClient()

    def fetch_dataset(
        self,
        year: int,
        period: int,
        max_departments: int | None = None,
    ) -> list[dict[str, Any]]:
        aggregated: dict[str, dict[str, Any]] = {}
        successful_departments = 0

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
            page = browser.new_page()
            page.set_default_timeout(self.timeout_ms)

            page.goto(SIGAA_TURMAS_URL, wait_until="domcontentloaded")
            departments = self._extract_departments_from_page(page)
            if max_departments is not None:
                departments = departments[:max_departments]

            for department_code, department_label in departments:
                html = self._fetch_department_results_html(page, department_code, year, period)
                if not html or self._parser._looks_like_invalid_state(html):
                    continue

                classes = self._parser._parse_classes_from_results(html, str(year), int(period), department_label)
                if classes:
                    successful_departments += 1

                for class_item in classes:
                    discipline_code = class_item["discipline"]["code"]
                    existing = aggregated.get(discipline_code)
                    if not existing:
                        aggregated[discipline_code] = class_item
                        continue
                    existing["classes"].extend(class_item["classes"])

            browser.close()

        if not aggregated:
            raise RuntimeError("Nao foi possivel extrair dados reais com navegador automatizado (Playwright).")

        dataset = list(aggregated.values())
        for item in dataset:
            dedup = {(c["code"], c.get("term", "")): c for c in item["classes"]}
            item["classes"] = list(dedup.values())

        if successful_departments == 0:
            raise RuntimeError("Consulta SIGAA browser sem departamentos processados com sucesso.")

        return dataset

    def _extract_departments_from_page(self, page) -> list[tuple[str, str]]:
        options = page.eval_on_selector_all(
            "select[name='formTurma:inputDepto'] option",
            """
            (items) => items
              .map((item) => ({ value: item.value, label: item.textContent || '' }))
              .filter((item) => item.value && item.value !== '0')
            """,
        )
        return [(item["value"], " ".join(item["label"].split())) for item in options]

    def _fetch_department_results_html(self, page, department_code: str, year: int, period: int) -> str:
        try:
            page.goto(SIGAA_TURMAS_URL, wait_until="domcontentloaded")
            page.select_option("select[name='formTurma:inputDepto']", department_code)
            page.fill("input[name='formTurma:inputAno']", str(year))
            page.select_option("select[name='formTurma:inputPeriodo']", str(period))

            # inputNivel vazio segue o comportamento do scraper da referencia.
            try:
                page.select_option("select[name='formTurma:inputNivel']", "")
            except PlaywrightTimeoutError:
                pass

            page.click("input[type='submit'][value='Buscar']")
            page.wait_for_load_state("networkidle")
            return page.content()
        except PlaywrightTimeoutError:
            return ""
