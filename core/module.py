"""Общий интерфейс задания: каждый участник наследует AnalysisModule."""
from abc import ABC, abstractmethod
from html import escape
from pathlib import Path

from core.forecast import Forecaster, MovingAverage
from core.table import Table, read_csv


class AnalysisModule(ABC):
    """Шаблонный метод run() задаёт порядок: чтение, таблица, графики, выводы."""

    key = ""            # идентификатор вкладки
    title = ""          # название вкладки
    sample = ""         # файл с данными по умолчанию
    fields = ()         # дополнительные поля: (имя, подпись, значение)

    def run(self, text: str, params: dict) -> str:
        table = read_csv(text or self.default_data())
        self.check(table)
        table = table.slice(self.number(params, "first", table.years[0]),
                            self.number(params, "last", table.years[-1]))
        forecaster: Forecaster = MovingAverage(self.number(params, "window", 3))
        horizon = self.number(params, "horizon", 5)
        forecasts = [forecaster.predict(c, horizon) for c in table.columns]
        return (self.summary(table, forecasts, params)
                + self.charts(table, forecasts)
                + self.html_table(table, forecasts))

    def default_data(self) -> str:
        path = Path(__file__).resolve().parent.parent / "data" / self.sample
        return path.read_text(encoding="utf-8")

    @staticmethod
    def number(params, name, default) -> int:
        value = str(params.get(name, "")).strip()
        try:
            return int(value) if value else default
        except ValueError:
            raise ValueError("В числовых полях нужны целые числа") from None

    @staticmethod
    def html_table(table: Table, forecasts: list) -> str:
        head = "".join(f"<th>{escape(h)}</th>" for h in table.headers)
        body = ""
        for columns, first, css in ((table.columns, table.years[0], ""),
                                    (forecasts, table.years[-1] + 1, "forecast")):
            for i, row in enumerate(zip(*columns)):
                cells = "".join(f"<td>{v:.2f}</td>" for v in row)
                body += f'<tr class="{css}"><td>{first + i}</td>{cells}</tr>'
        return (f"<h3>Данные (выделенные строки - прогноз)</h3>"
                f"<table><tr>{head}</tr>{body}</table>")

    def check(self, table: Table) -> None:
        """Проверка данных конкретного задания."""

    @abstractmethod
    def charts(self, table: Table, forecasts: list) -> str:
        """Графики в формате SVG."""

    @abstractmethod
    def summary(self, table: Table, forecasts: list, params: dict) -> str:
        """Вычисления по варианту."""
