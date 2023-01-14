import numpy as np
import matplotlib.pyplot as plt
from matplotlib import animation
from scipy.integrate import solve_ivp

import sys
sys.path.append('src')
from lib.geometry import Polyfunc
from lib.physics import Inertia, Constant, ODE
from lib.animation import Frame
from config.config import Parameters 

######################################
############    FUNCTIONS

rotate_poly = Polyfunc().rotate_poly
get_area = Polyfunc().get_area
get_cofm = Polyfunc().get_cofm
get_moi = Inertia().get_moi
constants = Constant()
param = Parameters()
#########################

#######################################################
############ VARIABLE INIT

# Scelgo il tipo di sezione da simulare, trasversale o longitudinale
poly, ext_pt = param.poly, param.ext_pt

# Plot limits: ideally the figure will not have to rescale during the animation
xmin, xmax = param.xmin, param.xmax
ymin, ymax = param.ymin, param.ymax
perturb_h = param.perturb_h  # ampiezza perturbazioni dalle onde [N*m]
perturb_v = param.perturb_v  # frequenza perturbazioni dalle onde [rad/s]
start_h = param.start_h      # punto di inizio y
start_theta = param.start_theta      # rotazione iniziale

# The time step (s): small, but not too small.
dt = param.dt
t_span = param.t_span

# Import the physical constant
G, rho_water, rho_solid = constants.G, constants.rho_water, constants.rho_solid

# Repeat the initial vertex at the end, for convenience.
vessel0 = np.array(poly + [poly[0]])

# Centre the vessel's local coordinates on its centre of mass.
vessel0 = vessel0 - get_cofm(vessel0)
#  rotate it here.
vessel0 = rotate_poly(vessel0, start_theta) 

# Get the (signed) area, mass, and weight of the vessel.
A = get_area(vessel0)   # real shape
M = rho_solid * abs(A)    # mass of shape with unitary thickness
Fg = np.array((0, -M * G))

# We also need the Iz component of the vessel's moment of inertia.
_, _, Iz = get_moi(vessel0, rho_solid)

# The centre of mass starts at this height above sea level.
# theta is the turning angle of the vessel from its initial orientation;
# G is the position of its centre of mass (in world coordinates).
theta, G = 0, np.array((0, start_h ))

# omega = dtheta / dt is the angular velocity; dh is the linear velocity.
omega, dh = 0, np.array((0,0))

#################################################
############ MAIN

if __name__ == '__main__':
    
    #####  
    # ODE SOLVER
    ode_sys = ODE( vessel0, ext_pt, M, Iz, perturb_h, perturb_v).ode_sys    # initialize ODE solver
    y0 = np.asarray( [ dh[0], dh[1], G[0], G[1], omega, theta ] )           # get initial status
    sol = solve_ivp(ode_sys, t_span=t_span, y0=y0, method='RK45', 
                    t_eval=None, min_step=dt/10., max_step=dt, dense_output=True,
                    events=None, vectorized=False)

    #### imposto gli array con la soluzione
    t = sol.t                                                                  # array del tempo in secondi
    #dh_sol = np.hstack( ( sol.y[0].reshape(-1,1), sol.y[1].reshape(-1,1) ) )   # array delle velocità
    G_sol =   np.hstack( (sol.y[2].reshape(-1,1), sol.y[3].reshape(-1,1)) )    # array delle posizioni del centro di massa
    #omega_sol = sol.y[4]                                                       # array delle velocità angolari
    theta_sol = sol.y[5]                                                       # array della posizione angolare
    ####

    frame = Frame(xmin, xmax, ymin, ymax, Fg, vessel0, ext_pt, G_sol, theta_sol)   # initialize animation
    
    ### ANIMATION
    ani = animation.FuncAnimation(frame.fig, frame.update_plot, len(t), blit=False, interval=10, repeat=True)
    plt.show()