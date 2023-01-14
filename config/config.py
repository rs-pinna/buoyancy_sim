import sys
sys.path.append('src')
from lib.vessel import Hull_lat, Hull_long

class Parameters():
    def __init__(self):
        self.poly, self.ext_pt = Hull_lat().shape()     # Scelgo il tipo di sezione da simulare, trasversale o longitudinale
        
        # Plot limits: ideally the figure will not have to rescale during the animation
        self.xmin, self.xmax = -50, 50
        self.ymin, self.ymax = -30, 10
        self.perturb_h = 2.**13  # ampiezza perturbazioni dalle onde [N*m]
        self.perturb_v = 2.**-2  # frequenza perturbazioni dalle onde [rad/s]
        self.start_h = 30.
        self.start_theta = 0.1
        self.dt = 0.1               # The time step (s): small, but not too small.
        self.t_span = [0,100]