import random
from base import Vehicle
from datetime import datetime

class Location:
    def __init__(self,id , city, district, street):
        self.__id = id
        self.__city = city
        self.__district = district
        self.__street = street

    @property
    def id(self):
        return self.__id

    def location_info(self):
        return f"{self.__street}, {self.__district}, {self.__city}"
    
    def __str__(self):
        return self.location_info()
    
    @staticmethod
    def is_valid_id(loc_id):
        return isinstance(loc_id, int) and loc_id > 0

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"],
            city=data["city"],
            district=data["district"],
            street=data["street"]
        )
    


# Araç sınıfı
class Car(Vehicle):
    def __init__(self, license_plate, speed, location, vehicle_type):
        super().__init__(license_plate, speed, location, vehicle_type)


    def random_behavior(self):
        sans = random.randint(1, 100)
        
        if sans <= 10:
            self.speed = random.randint(10, 50)
        else:
            self.speed = 0
            

    def vehicle_info(self):
        return super().vehicle_info()
    
    @staticmethod
    def default_speed():
        return 0

    @classmethod
    def create(cls, license_plate, location, speed=None):
        if speed is None:
            speed = cls.default_speed()
        return cls(license_plate, speed, location, "Car")
    

#Otobüs sınıfı
class Bus(Vehicle):
    def __init__(self, license_plate, speed,location, vehicle_type):
        super().__init__(license_plate, speed,location, vehicle_type)
        self.pasenger_count = random.randint(10, 50)
        
    def random_behavior(self):
        sans = random.randint(1, 100)
        if sans <= 3:
            self.speed = random.randint(10, 30)
        else:
            self.speed = 0
    
    def vehicle_info(self):
        return super().vehicle_info().replace("ARAÇ", "OTOBÜS") + f"\nYolcu Sayısı: {self.pasenger_count}\n--------------------------------"
    
    @staticmethod
    def default_speed():
        return 0

    @classmethod
    def create(cls, license_plate, location, speed=None):
        if speed is None:
            speed = cls.default_speed()
        return cls(license_plate, speed, location, "Bus")
   
#Motosiklet sınıfı 
class Motorcycle(Vehicle):
    def __init__(self, license_plate, speed, location, vehicle_type):
        super().__init__(license_plate, speed, location, vehicle_type)
    
    def random_behavior(self):
        sans = random.randint(1, 100)
        if sans <= 20:
            self.speed = random.randint(20, 80)
        else:
            self.speed = 0
    
    def vehicle_info(self):
        return super().vehicle_info().replace("ARAÇ", "MOTOSİKLET") + f"\n--------------------------------"
    
    @staticmethod
    def default_speed():
        return 0

    @classmethod
    def create(cls, license_plate, location, speed=None):
        if speed is None:
            speed = cls.default_speed()
        return cls(license_plate, speed, location, "Motorcycle")
    
#Ambulans sınıfı 
class Ambulance(Vehicle):
    def __init__(self, license_plate, speed, location, vehicle_type):
        super().__init__(license_plate, speed, location, vehicle_type)
        self.is_emergency = False 
    def random_behavior(self):
        sans = random.randint(1, 100)
        if sans <= 50:
            is_emergency = True
            self.speed = random.randint(80, 150)
        else:
            self.speed = 0
    def vehicle_info(self):
        return super().vehicle_info().replace("ARAÇ", "AMBULANS") + f"\n[!] ACİL DURUM ARACI\n--------------------------------"
    
    @staticmethod
    def default_speed():
        return 0

    @classmethod
    def create(cls, license_plate, location, speed=None):
        if speed is None:
            speed = cls.default_speed()
        return cls(license_plate, speed, location, "Ambulance")
       


# Ceza fişi sınıfı
class ViolationTicket:
    def __init__(self, license_plate, reason, amount):
        self.__license_plate = license_plate
        self.__reason = reason
        self.__amount = amount
        self.date = datetime.now().strftime("%Y-%m-%d %H:%M")
        
    @property
    def license_plate(self):
        return self.__license_plate
    @property
    def reason(self):
        return self.__reason
    @property
    def amount(self):
        return self.__amount

    def print_ticket(self):
        print(f"\n------------ CEZA FİŞİ ------------")
        print(f"Plaka  : {self.license_plate}")
        print(f"Sebep  : {self.reason}")
        print(f"Tutar  : {self.amount} TL")
        print(f"Tarih  : {self.date}")
        print(f"\n-------------------------------------")
    
    # Yüksek hız ceza hesaplama
    @staticmethod
    def calculate_speeding_fine(speed, limit=100):
        diff = speed - limit
        if diff <= 0: 
            return 0
        if diff <= 20:
            return 1000.0
        elif diff <= 40:
            return 1500.0
        else:
            return 2000.0

    @classmethod
    def create_speeding_ticket(cls, license_plate, current_speed):
        fine = cls.calculate_speeding_fine(current_speed, limit=90)
        reason = f"Hız Sınırı İhlali ({current_speed} km/s)"
        return cls(license_plate, reason, fine)
    
    
    # Kırmızı ışık ceza hesaplama
    @staticmethod
    def calculate_red_light_fine(pass_speed):
        if pass_speed < 30:
            return 800.0  
        elif pass_speed < 60:
            return 1500.0 
        else:
            return 2500.0 

    @classmethod
    def create_red_light_ticket(cls, license_plate, current_speed):
        fine = cls.calculate_red_light_fine(current_speed)
        reason = f"Kırmızı Işık İhlali (Geçiş Hızı: {current_speed} km/s)"
        return cls(license_plate, reason, fine)
    
