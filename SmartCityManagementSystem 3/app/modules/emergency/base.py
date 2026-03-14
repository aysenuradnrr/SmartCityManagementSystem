from abc import ABC, abstractmethod
import math

class EmergencyUnit(ABC): # Soyut Sınıf (Abstraction)
    def __init__(self, unit_id, unit_type, current_location, availability=True):
        # KAPSÜLLEME (Encapsulation): Özellikler '_' ile korunuyor
        self._unit_id = unit_id
        self._unit_type = unit_type
        self._current_location = current_location
        self._availability = availability
        EmergencyUnit._total_units_created += 1
         
    _total_units_created = 0

    @classmethod # BU SATIRIN EKSİK OLMADIĞINDAN EMİN OL
    def get_total_units(cls):
        return f"Sistemde toplam {cls.unit_count} acil durum birimi kayıtlıdır."    

    @staticmethod # STATİK METOT 
    def distance_between(loc1, loc2):
        return math.sqrt((loc1[0]-loc2[0])**2 + (loc1[1]-loc2[1])**2)    

    # KAPSÜLLEME: Getter ve Setter metotları
    @property
    def unit_id(self): return self._unit_id
    @property
    def unit_type(self): return self._unit_type  
    @property
    def current_location(self): return self._current_location
    
    @current_location.setter 
    def current_location(self, new_loc): self._current_location = new_loc

    @property
    def availability(self): return self._availability
    @availability.setter
    def availability(self, status): self._availability = status

    @abstractmethod # Soyut Metot (Alt sınıflarda doldurulmalı)
    def report_status(self): pass      
    
    @abstractmethod # Soyut Metot
    def handle_incident(self, incident): pass

    def get_total_units(cls):
        return f"Sistemde toplam {cls.unit_count} birim kayıtlı."

    