
from enum import Enum, auto

# Altyapilar
class UtilityType(Enum):
    ELECTRICITY = "Elektrik"
    WATER = "Su"
    GAS = "Doğalgaz"
    SOLAR = "Güneş Enerjisi"
    WIND = "Rüzgar Enerjisi"
    SEWAGE = "Kanalizasyon"

# cihazlarin durumunu gösteriyor
class DeviceStatus(Enum):
    ACTIVE = "Aktif"
    PASSIVE = "Pasif"
    MAINTENANCE = "Bakımda"
    BROKEN = "Arızalı"
    OFFLINE = "Çevrimdışı"
    CRITICAL = "Kritik Seviye"

# Fatura tarifelerini belirten türler
class TariffType(Enum):
    RESIDENTIAL = "Mesken"
    COMMERCIAL = "Ticarethane"
    INDUSTRIAL = "Sanayi"
    GOVERNMENT = "Kamu"

"""Bakim öncelik seviyeleri"""
class MaintenancePriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4
    