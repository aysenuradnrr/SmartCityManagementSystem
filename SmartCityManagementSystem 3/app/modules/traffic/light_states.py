from base import TrafficLightState

class RedLightState(TrafficLightState):
    def __init__(self, duration=10):
        self._duration = duration

    @property
    def color_code(self):
        return "KIRMIZI"
    
    @property
    def duration(self):
        return self._duration

    def next_state(self):
        return YellowToGreenState() 
    
class YellowToGreenState(TrafficLightState):
    @property
    def color_code(self):
        return "SARI" 
    
    @property
    def duration(self):
        return 3

    def next_state(self):
        return GreenLightState(duration=10)

class GreenLightState(TrafficLightState):
    def __init__(self, duration=10):
        self._duration = duration

    @property
    def color_code(self):
        return "YEŞİL"
    
    @property
    def duration(self):
        return self._duration

    def next_state(self):
        return YellowToRedState()

class YellowToRedState(TrafficLightState):
    @property
    def color_code(self):
        return "SARI"
    
    @property
    def duration(self):
        return 3

    def next_state(self):
        return RedLightState()