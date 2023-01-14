import numpy as np

import sys
sys.path.append('src')
from lib.geometry import Polyfunc
from config.config import Parameters

######################################
############    FUNCTIONS

canonicalize_poly = Polyfunc().canonicalize_poly
rotate_poly = Polyfunc().rotate_poly
get_area = Polyfunc().get_area
get_cofm = Polyfunc().get_cofm
get_median = Polyfunc().get_median
get_zero_crossing = Polyfunc().get_zero_crossing
get_displaced_water_poly = Polyfunc().get_displaced_water_poly
get_B = Polyfunc().get_B
par = Parameters().dict
#########################


class Constant:
    def __init__(self):
        
        self.dict = {
            'g' : 9.81,
            'rho_water' : 1.027,
            'rho_solid' : 7    
        }

class Forces:

    def __init__(self):
        self.g = Constant().dict['g'] # gravity constant, m/s**2
        self.rho_w = Constant().dict['rho_water'] # water density, kg/m-3

    def gravity(self, m):
        """
        Gravity force.
        """
        import numpy as np
        F = np.array([0, 0, -self.g * m])
        return F        

    def buoy(self, volume):
        """
        buoyancy force.
        """
        import numpy as np
        F = np.array([0, 0, self.g * self.rho_w * volume])
        return F
    
class Inertia:
    
    def __init__(self) -> None:
        pass
    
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

class ODE:
    def __init__(self, vessel0, M, Iz):
        self.vessel0 = vessel0
        self.ext_pt = par['ext_pt']
        self.M = M
        self.Iz = Iz
        self.perturb_h = par['perturb_h']
        self.perturb_v = par['perturb_v']
        self.perturb_linear = par['perturb_linear']
        self.perturb_angular = par['perturb_angular']
        self.g = Constant().dict['g']
        self.rho_water = Constant().dict['rho_water']
      
    def ode_sys(self, t, y):
        """
        System of ODE to solve 

        Parameters
        ----------
        t : time array
        y : array (5,1) of integrated x velocity, y velocity, linear x position, y position, angular velocity and position
        Returns
        -------
        _type_
            _description_
        """
        
        dh = [ y[0], y[1] ]   # linear velocity (2,1)
        G = [ y[2], y[3] ]    # linear position (2,1)
        omega = y[4]            # angular velocity (1,1)
        theta = y[5]            # angular position (1,1)
        
        # Rotate and translate a copy of the original vessel into its current.
        # position.
        vessel = rotate_poly( self.vessel0, theta)
        vessel = vessel + G
        vessel_os = np.array( [ vessel[i] for i in self.ext_pt] )
        vessel_os = np.vstack( (vessel_os, vessel[0]))
        
        ###########
        B, _, Adisplaced = get_B(vessel_os)  
        dh_frict = par['lin_frict']*np.abs(Adisplaced)
        omega_frict = par['ang_frict']**np.abs( Adisplaced )
        perturb = self.perturb_h * (np.sin( self.perturb_v*t) if np.sin( self.perturb_v*t) > 0.97 else 0   )
                
        #### Linear motion
        # Resultant force on the vessel
        Ff = - np.multiply( dh_frict, dh)           # forza attrito
        Fg = np.array((0, - self.M * self.g))
        Fb = np.array((0, self.rho_water * abs(Adisplaced) * self.g))  # Forza galleggiamento
        F = Fg + Fb + Ff + [0, -self.perturb_linear*perturb]
        # Net linear acceleration.
        a = F / self.M
        
        ##### Angular motion
        if B is not None:
            # Vector from G to B
            r = B - G
            # Torque about G
            tau_buoy = np.cross(r, Fb)                          # momento di galleggiamento
            tau_frict = - np.multiply(omega_frict, omega)       # momento di attrito          # wave perturbation
            tau = tau_buoy + tau_frict + self.perturb_angular*perturb               # momento netto
            alpha = tau / self.Iz
        else:
            alpha = 0
            
        ### Derivate da integrare
        dhdt = a                # accelerazione lineare (ax, ay)
        dGdt = dh               # velocita lineare (vx, vy)
        domegadt = alpha        # accelerazione angolare (wz)
        dthetadt = omega        # velocita angolare (az)
        
        return np.asarray( [ dhdt[0], dhdt[1], dGdt[0], dGdt[1], domegadt, dthetadt])
#############################################