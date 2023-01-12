import sys
sys.path.append('src')
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import animation
from scipy.integrate import solve_ivp
from lib.geometry import Polyfunc
from lib.physics import Forces, Inertia, Constant
from lib.vessel import Hull_lat, Hull_long
#from lib.animation import update


######################################
############    FUNCTIONS

canonicalize_poly = Polyfunc().canonicalize_poly
rotate_poly = Polyfunc().rotate_poly
get_area = Polyfunc().get_area
get_cofm = Polyfunc().get_cofm
get_median = Polyfunc().get_median
get_zero_crossing = Polyfunc().get_zero_crossing
get_displaced_water_poly = Polyfunc().get_displaced_water_poly
apply_friction = Forces().apply_friction
get_moi = Inertia().get_moi
constants = Constant()
#########################

###################################
def get_B(iceberg_os):
    # Which vertices are submerged (have their y-coordinate negative)?
    submerged = (iceberg_os[:,1] <= 0)
    nsubmerged = sum(submerged)

    iceberg_in_water = True
    if nsubmerged in (0, 1):
        # The iceberg is in the air above the surface of the sea.
        B = None
        displaced_water = None
        Adisplaced = 0
        iceberg_in_water = False

    if iceberg_in_water:
        # Apply some frictional forces which damp the motion in water.
        if nsubmerged == len(submerged):
            # The iceberg is fully submerged.
            displaced_water = iceberg_os
        else:
            displaced_water = get_displaced_water_poly(iceberg_os, submerged)
            # position of the centre of buoyancy.
        
        B = get_cofm(displaced_water)
        Adisplaced = get_area(displaced_water)
        
    return B, displaced_water, Adisplaced
###############################

##################
# update function with a ODE solver
def ode_sys(t, y):    
    dh = [ y[0], y[1] ]   # linear velocity
    G = [ y[2], y[3] ]    # linear position
    omega = y[4]            # angular velocity
    theta = y[5]            # angular position
    
    # Rotate and translate a copy of the original iceberg into its current.
    # position.
    iceberg = rotate_poly(iceberg0, theta)
    iceberg = iceberg + G
    iceberg_os = np.array( [ iceberg[i] for i in ext_pt] )
    iceberg_os = np.vstack( (iceberg_os, iceberg[0]))
    
    ###########
    B, _, Adisplaced = get_B(iceberg_os)  
    dh_frict = np.abs(Adisplaced)
    omega_frict = 10*np.abs( Adisplaced )
    
    
    #### Linear motion
    # Resultant force on the iceberg
    Ff = - np.multiply( dh_frict, dh)           # forza attrito
    Fb = np.array((0, constants.rho_water * abs(Adisplaced) * g))  # Forza galleggiamento
    F = Fg + Fb + Ff
    # Net linear acceleration.
    a = F / M
    
    ##### Angular motion
    if B is not None:
        # Vector from G to B
        r = B - G
        # Torque about G
        tau = np.cross(r, Fb) - np.multiply(omega_frict, omega)
        alpha = tau / Iz
    else:
        alpha = 0
        
    
    dhdt = a                # accelerazione lineare (ax, ay)
    dGdt = dh               # velocita lineare (vx, vy)
    domegadt = alpha        # accelerazione angolare (wz)
    dthetadt = omega        # velocita angolare (az)
    
    return np.asarray( [ dhdt[0], dhdt[1], dGdt[0], dGdt[1], domegadt, dthetadt])
#############################################

#######################################
def update_plot(it):
    print('iteration #{}'.format(it))
    
    G_= G_sol[it]
    theta_ = theta_sol[it]
    
    # Rotate and translate a copy of the original iceberg into its current.
    # position.
    iceberg = rotate_poly(iceberg0, theta_)
    iceberg = iceberg + G_
    iceberg_os = np.array( [ iceberg[i] for i in ext_pt] )
    iceberg_os = np.vstack( (iceberg_os, iceberg[0]))
    B, displaced_water, _ = get_B(iceberg_os)
    
    ######
    # Now plot the scene for this frame of the animation.
    ax.clear()

    # Plot the sea patch
    sea_patch = plt.Rectangle((xmin, ymin), width, -ymin, fc='#8888ff')
    ax.add_patch(sea_patch)

    # The vessel itself, in its current orientation and position.
    poly_patch = plt.Polygon(iceberg, fc='#ddddff', ec='k')
    ax.add_patch(poly_patch)

    if B is not None:
        # Draw the submerged part of the vessel in a different colour.
        poly_patch = plt.Polygon(displaced_water, fc='#ffdddd', ec='k')
        ax.add_patch(poly_patch)

        # Indicate the position of the centre of buoyancy.
        bofm_patch = plt.Circle(B, 0.2, fc='b')
        ax.add_patch(bofm_patch)

    # Indicate the position of the centre of mass.
    cofm_patch = plt.Circle(G_, 0.2, fc='r')
    ax.add_patch(cofm_patch)
    
    # Indicate the position of the median of the ship
    med = get_median(iceberg)
    med_patch = plt.Circle(med, 0.2, fc='k')
    ax.add_patch(med_patch)
    
    # Indicate the position of the centre of mass outer shape.
    cofm_os_patch = plt.Circle( get_cofm(iceberg_os), 0.2, fc='g')
    ax.add_patch(cofm_os_patch)

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.axis('equal')
    # Plot the vertical symmetry axis
    symm_axis = plt.Rectangle((0, ymin), 0.05, 5*ymax, fc='#8858ff', ec='k', alpha=0.2)
    ax.add_patch(symm_axis)
    ########################################################

########################
### USER INPUT

# Scelgo il tipo di sezione da simulare, trasversale o longitudinale
poly, ext_pt = Hull_lat().shape()

# Plot limits: ideally the figure will not have to rescale during the animation
xmin, xmax = -50, 50
ymin, ymax = -30, 10
width, height = xmax - xmin, ymax - ymin

perturb = 0  # ampiezza perturbazioni dalle onde
start_h = 15
start_theta = 0.1

# The time step (s): small, but not too small.
dt = 0.1
t_span = [0,100] 
#######################################
############ VARIABLE INIT

# Import the physical constant
g, rho_water, rho_ice = constants.G, constants.rho_water, constants.rho_solid

# Repeat the initial vertex at the end, for convenience.
iceberg0 = np.array(poly + [poly[0]])
iceberg_os0 = np.array( [ poly[i] for i in ext_pt] + [poly[0]])

delta_os =  get_cofm(iceberg_os0) - get_cofm(iceberg0)   
real_cofm = get_cofm(iceberg0)
os_cofm = get_cofm(iceberg_os0)

# Centre the iceberg's local coordinates on its centre of mass.
iceberg0 = iceberg0 - get_cofm(iceberg0)
iceberg_os0 = iceberg_os0 - get_cofm(iceberg_os0)

# We might want to start the iceberg off in some different orientation:
# if so, rotate it here.
iceberg0 = rotate_poly(iceberg0, start_theta)
iceberg_os0 = rotate_poly(iceberg_os0, start_theta)

# Get the (signed) area, mass, and weight of the vessel.
A = get_area(iceberg0)   # real shape
A_os = get_area(iceberg_os0)   # outer shape
M = rho_ice * abs(A)    # mass of shape with unitary thickness
Fg = np.array((0, -M * g))

# We also need the Iz component of the iceberg's moment of inertia.
_, _, Iz = get_moi(iceberg0, rho_ice)

fig, ax = plt.subplots()
ax.set_xlim(xmin, xmax)
ax.set_ylim(ymin, ymax)

# We would prefer equal distances in the x- and y-directions to look the same.
ax.axis('equal')

# The centre of mass starts at this height above sea level.
h = start_h
# theta is the turning angle of the iceberg from its initial orientation;
# G is the position of its centre of mass (in world coordinates).
theta, G = 0, np.array((0, h))
#G_os = np.array((0 + delta_os[0], h+ delta_os[1]))
# omega = dtheta / dt is the angular velocity; dh is the linear velocity.
omega, dh = 0, np.array((0,0))


#######################################
############ MAIN

#####  
# ODE SOLVER
y0 = np.asarray( [ dh[0], dh[1], G[0], G[1], omega, theta ] )
sol = solve_ivp(ode_sys, t_span=t_span, y0=y0, method='RK45', t_eval=None, min_step=dt/10., max_step=dt, dense_output=True, events=None, vectorized=False)

# imposto gli array con la soluzione
t = sol.t                                                                  # array del tempo in secondi
dh_sol = np.hstack( ( sol.y[0].reshape(-1,1), sol.y[1].reshape(-1,1) ) )   # array delle velocità
G_sol =   np.hstack( (sol.y[2].reshape(-1,1), sol.y[3].reshape(-1,1)) )    # array delle posizioni del centro di massa
omega_sol = sol.y[4]                                                       # array delle velocità angolari
theta_sol = sol.y[5]                                                       # array della posizione angolare
####

if __name__ == '__main__':
    ani = animation.FuncAnimation(fig, update_plot, len(t), blit=False, interval=1, repeat=True)
    plt.show()