class Gravity(object):
    
    """Gravity force."""

    def __init__(self, m):
        self.m = m
        self.G = 9.81 # gravity constant, m/s**2

    def force(self):
        import numpy as np
        F = np.array([0, 0, -self.G * self.m])
        return F
    
class Buoy(object):
    
    """Buoyancy force."""
    
    def __init__(self, v):
        self.v = v
        self.G = 9.81 # gravity constant, m/s**2
        self.rho = 1.2 # water density, kg/m-3

    def force(self):
        import numpy as np
        F = np.array([0, 0, self.G * self.rho * self.v])
        return F