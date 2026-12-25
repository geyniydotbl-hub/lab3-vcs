"""Построение линейного графика в формате SVG."""
from html import escape

COLORS = ["#2563eb", "#dc2626", "#16a34a", "#9333ea", "#ea580c"]


class LineChart:
    """Факт рисуется сплошной линией, прогноз - пунктирной."""

    WIDTH, HEIGHT, LEFT, TOP, BOTTOM = 820, 340, 60, 40, 30

    def __init__(self, title: str, years: list):
        self._title = title
        self._years = years
        self._series = []

    def add(self, name: str, values: list, forecast: list):
        self._series.append((name, values, forecast))

    def render(self) -> str:
        total = len(self._years) + max(len(f) for _, _, f in self._series)
        everything = [v for _, a, b in self._series for v in a + b]
        low, high = min(0, min(everything)), max(everything) * 1.1 or 1
        step = (self.WIDTH - self.LEFT - 20) / (total - 1)
        plot = self.HEIGHT - self.TOP - self.BOTTOM

        def x(i):
            return self.LEFT + i * step

        def y(v):
            return self.TOP + plot * (high - v) / (high - low)

        out = [f'<svg viewBox="0 0 {self.WIDTH} {self.HEIGHT}">',
               f'<text x="{self.LEFT}" y="16" class="h">{escape(self._title)}</text>']
        for k in range(6):                      # сетка и подписи оси Y
            v = low + (high - low) * k / 5
            out.append(f'<line x1="{self.LEFT}" x2="{self.WIDTH - 20}" y1="{y(v)}"'
                       f' y2="{y(v)}" stroke="#ddd"/>'
                       f'<text x="4" y="{y(v) + 4}">{v:.1f}</text>')
        for i in range(0, total, 1 if total <= 22 else 2):   # ось X
            out.append(f'<text x="{x(i) - 14}" y="{self.HEIGHT - 8}">'
                       f'{self._years[0] + i}</text>')
        for n, (name, values, forecast) in enumerate(self._series):
            color = COLORS[n % len(COLORS)]
            start = len(values) - 1
            for points, first, dash in ((values, 0, ""),
                                        ([values[-1]] + forecast, start, "6 4")):
                path = " ".join(f"{x(first + i):.1f},{y(v):.1f}"
                                for i, v in enumerate(points))
                out.append(f'<polyline points="{path}" fill="none" stroke="{color}"'
                           f' stroke-width="2.5" stroke-dasharray="{dash}"/>')
            out.append(f'<text x="{self.LEFT + n * 150}" y="32" fill="{color}">'
                       f'● {escape(name)}</text>')
        return "".join(out) + "</svg>"
