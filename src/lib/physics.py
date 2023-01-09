import numpy as np

class Constant:
    def __init__(self):
        self.G = 9.81
        self.rho_water = 1.027
        self.rho_solid = 7

class Forces:

    def __init__(self):
        self.G = Constant().G # gravity constant, m/s**2
        self.rho_w = Constant().rho_solid # water density, kg/m-3

    def gravity(self, m):
        """
        Gravity force.
        """
        import numpy as np
        F = np.array([0, 0, -self.G * m])
        return F        

    def buoy(self, volume):
        """
        buoyancy force.
        """
        import numpy as np
        F = np.array([0, 0, self.G * self.rho_w * volume])
        return F
    
    def apply_friction(self, omega, dh):
        """
        Apply frictional forces to the angular and linear velocities.
        """

    # Hard friction: angular and linear velocities are immediately quenched.
    # after movement.
    # return 0, np.array((0,0))

    # Intermediate friction: reduce the velocities by some fraction.
        return omega * 0.9, dh * 0.6
    
class Inertia:
    
    def __init__(self):
        self.G = 9.81 # gravity constant, m/s**2
        self.rho_w = 1.027 # water density, kg/m-3
    
    def get_moi(self, xy, rho):
        """Return the moment of inertia of the polygon xy with density rho.

        xy is a (N+1,0) NumPy array defining the N polygon vertices, but repeating
        the first vertex as its last element.

        """

        x, y = xy.T
        Ix = rho * np.abs(np.sum((x[:-1]*y[1:] - x[1:]*y[:-1]) *
                    (y[:-1]**2 + y[:-1]*y[1:] + y[1:]**2)) / 12)
        Iy = rho * np.abs(np.sum((x[:-1]*y[1:] - x[1:]*y[:-1]) *
                    (x[:-1]**2 + x[:-1]*x[1:] + x[1:]**2)) / 12)
        # Perpendicular axis theorem.
        Iz = Ix + Iy
        return Ix, Iy, Iz