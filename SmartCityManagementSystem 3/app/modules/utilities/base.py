from abc import ABC, abstractmethod
from datetime import datetime
from enums import DeviceStatus, UtilityType
from exceptions import NegativeValueError

# Tüm cihazların türeyeceği soyut temel sınıf
class UtilityDevice(ABC):
    def __init__(self, device_id, location, u_type):
        self._device_id = device_id
        self._location = location
        self._utility_type = u_type
        self._status = DeviceStatus.ACTIVE
        self._installation_date = datetime.now()
        self._last_maintenance = datetime.now()
        self._usage_count = 0

    # id okuma property
    @property
    def device_id(self):
        return self._device_id

    # Lokasyon okuma ve yazma property
    @property
    def location(self):
        return self._location

    # Lokasyon değiştirirken kontrol
    @location.setter
    def location(self, value):
        if not value:
            raise ValueError("Lokasyon boş olamaz.")
        self._location = value

    # Durum bilgisi property
    @property
    def status(self):
        return self._status

    # Durum değiştirme
    @status.setter
    def status(self, new_status):
        if not isinstance(new_status, DeviceStatus):
            print("Hata: Geçersiz durum nesnesi.")
            return
        self._status = new_status

    # Soyut metot Tüketim hesaplama
    @abstractmethod
    def calculate_consumption(self, hours):
        pass

    # Soyut metot Sağlık kontrolü
    @abstractmethod
    def perform_health_check(self):
        pass

    # Ortak metot Cihaz bilgilerini getir
    def get_details(self):
        return {
            "id": self._device_id,
            "type": self._utility_type.value,
            "loc": self._location,
            "status": self._status.value
        }
 