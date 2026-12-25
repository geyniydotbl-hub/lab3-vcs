"""Вариант 10: инфляция в России и будущая стоимость товара."""
from html import escape

from core.chart import LineChart
from core.module import AnalysisModule


class InflationModule(AnalysisModule):
    key = "inflation"
    title = "Инфляция"
    sample = "inflation.csv"
    fields = (("product", "Товар или услуга", "Кофе"),
              ("price", "Цена сейчас, руб.", "200"))

    def summary(self, table, forecasts, params):
        try:
            price = float(str(params.get("price", "200")).replace(",", "."))
        except ValueError:
            raise ValueError("Цена должна быть числом") from None
        if not 0 < price < 1e12:
            raise ValueError("Цена должна быть положительным числом")
        future = price
        for percent in forecasts[0]:            # сложный процент по годам
            future *= 1 + percent / 100
        product = escape(str(params.get("product", "Товар")).strip() or "Товар")
        year = table.years[-1] + len(forecasts[0])
        return (f"<h3>Прогноз стоимости</h3><p>{product}: сейчас {price:.2f} руб., "
                f"в {year} году около <b>{future:.2f} руб.</b></p>")

    def charts(self, table, forecasts):
        chart = LineChart("Инфляция, % за год (пунктир - прогноз)", table.years)
        chart.add("Инфляция", table.columns[0], forecasts[0])
        return chart.render()
