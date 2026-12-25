"""Вариант 9: цены на первичном рынке жилья в России."""
from html import escape

from core.chart import LineChart
from core.module import AnalysisModule


class HousingModule(AnalysisModule):
    key = "housing"
    title = "Цены на жильё"
    sample = "housing.csv"

    def check(self, table):
        if any(v <= 0 for column in table.columns for v in column):
            raise ValueError("Цена должна быть положительной")

    def summary(self, table, forecasts, params):
        # изменение цены каждого типа квартир за период, %
        changes = {name: (column[-1] / column[0] - 1) * 100
                   for name, column in zip(table.headers[1:], table.columns)}
        leader = max(changes, key=changes.get)
        cheaper = [f"{n} ({c:.1f}%)" for n, c in changes.items() if c < 0]
        if cheaper:
            fall = "Подешевели: " + ", ".join(cheaper)
        else:
            slow = min(changes, key=changes.get)
            fall = (f"Подешевевших за период нет, меньше всего подорожали: "
                    f"{slow} (+{changes[slow]:.1f}%)")
        # самое сильное падение между соседними годами
        steps = [((c[i] / c[i - 1] - 1) * 100, name, table.years[i])
                 for name, c in zip(table.headers[1:], table.columns)
                 for i in range(1, len(c))]
        value, name, year = min(steps)
        drop = (f"Самое сильное падение за год: {name}, {year} ({value:.1f}%)"
                if value < 0 else "Падения цен по годам не было")
        return (f"<h3>Итоги за {table.years[0]}-{table.years[-1]}</h3>"
                f"<p>Сильнее всего подорожали: <b>{escape(leader)}</b> "
                f"(+{changes[leader]:.1f}%)<br>{escape(fall)}<br>{escape(drop)}</p>")

    def charts(self, table, forecasts):
        chart = LineChart("Цена 1 кв. м, тыс. руб. (пунктир - прогноз)", table.years)
        for name, values, future in zip(table.headers[1:], table.columns, forecasts):
            chart.add(name, values, future)
        return chart.render()
