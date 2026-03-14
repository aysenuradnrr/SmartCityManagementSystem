# Temel hata sınıfı
class UtilitiesBaseException(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(self.message)

# Negatif değer girildiğinde fırlatılacak hata
class NegativeValueError(UtilitiesBaseException):
    def __init__(self, value, field_name):
        self.message = f"Hata: {field_name} alanı negatif olamaz! Girilen: {value}"
        super().__init__(self.message)

# Cihaz kapalıyken işlem yapılırsa çıkan hata
class DeviceOfflineError(UtilitiesBaseException):
    def __init__(self, device_id):
        self.message = f"Hata: {device_id} ID'li cihaz çevrimdışı, işlem yapılamaz."
        super().__init__(self.message)

# Kritik seviye (taşma, yüksek voltaj) hatası
class CriticalLevelError(UtilitiesBaseException):
    def __init__(self, current_level, max_level):
        self.message = f"ALARM: Mevcut seviye ({current_level}) limiti ({max_level}) aştı!"
        super().__init__(self.message)

# Yetkisiz işlem hatası
class UnauthorizedAccessError(UtilitiesBaseException):
    pass

# Bakım gerekli hatası
class MaintenanceRequiredError(UtilitiesBaseException):
    def __init__(self, last_date):
        self.message = f"Cihazın bakımı gecikti! Son bakım: {last_date}"
        super().__init__(self.message)