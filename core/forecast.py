"""Статистическое прогнозирование временного ряда."""
from abc import ABC, abstractmethod


class Forecaster(ABC):
    """Общий интерфейс любого метода прогнозирования."""

    @abstractmethod
    def predict(self, values: list, horizon: int) -> list:
        """Возвращает horizon следующих значений ряда."""


class MovingAverage(Forecaster):
    """Экстраполяция по скользящей средней с окном n."""

    def __init__(self, window: int):
        if window < 1:
            raise ValueError("Окно n должно быть не меньше 1")
        self._window = window

    def predict(self, values, horizon):
        if self._window > len(values):
            raise ValueError(f"Окно n не может быть больше {len(values)}")
        if not 1 <= horizon <= 30:
            raise ValueError("Число лет прогноза N: от 1 до 30")
        series = list(values)
        for _ in range(horizon):
            # каждый прогноз участвует в расчёте следующего
            series.append(sum(series[-self._window:]) / self._window)
        return series[len(values):]
