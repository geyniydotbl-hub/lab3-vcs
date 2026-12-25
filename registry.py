"""Вкладки приложения. Каждый участник добавляет сюда свой модуль."""
from modules.housing import HousingModule
from modules.inflation import InflationModule

MODULES = [
    HousingModule(),
    InflationModule(),
]
