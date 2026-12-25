"""Чтение таблиц из CSV: первый столбец - год, остальные - числа."""
import csv
import io
from dataclasses import dataclass


@dataclass(frozen=True)
class Table:
    headers: list      # названия столбцов
    years: list        # годы по возрастанию
    columns: list      # по списку значений на каждый столбец, кроме года

    def slice(self, first: int, last: int) -> "Table":
        """Часть таблицы за выбранный период."""
        ids = [i for i, y in enumerate(self.years) if first <= y <= last]
        if len(ids) < 2:
            raise ValueError("В периоде должно быть не меньше двух лет")
        return Table(self.headers, [self.years[i] for i in ids],
                     [[c[i] for i in ids] for c in self.columns])


def read_csv(text: str) -> Table:
    rows = [r for r in csv.reader(io.StringIO(text.lstrip("\ufeff")),
                                  delimiter=";") if r]
    if len(rows) < 3 or len(rows[0]) < 2:
        raise ValueError("Нужен CSV с разделителем ';' и минимум двумя годами")
    try:
        data = sorted([int(r[0])] + [float(v.replace(",", ".")) for v in r[1:]]
                      for r in rows[1:])
    except ValueError:
        raise ValueError("В файле есть нечисловые значения") from None
    if any(len(r) != len(rows[0]) for r in data):
        raise ValueError("В строках разное число столбцов")
    columns = [list(c) for c in zip(*data)]
    return Table(rows[0], columns[0], columns[1:])
