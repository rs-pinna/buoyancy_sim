import sys
sys.path.append('src')
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import animation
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

########################
### Scelgo il tipo di sezione da simulare, trasversale o longitudinale

poly, ext_pt = Hull_lat().shape()

# Plot limits: ideally the figure will not have to rescale during the animation
xmin, xmax = -50, 50
ymin, ymax = -30, 10
width, height = xmax - xmin, ymax - ymin

perturb = 2  # ampiezza perturbazioni dalle onde
start_h = 15
start_theta = 0

# The time step (s): small, but not too small.
dt = 0.1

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

# Get the (signed) area, mass, and weight of the iceberg.
A = get_area(iceberg0)
A_os = get_area(iceberg_os0)
M = rho_ice * abs(A)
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
G_os = np.array((0 + delta_os[0], h+ delta_os[1]))
# omega = dtheta / dt is the angular velocity; dh is the linear velocity.
omega, dh = 0, np.array((0,0))


#######################################
############ MAIN

def update(it):
    """Update the animation for iteration number it."""

    global omega, dh, G, G_os, theta

    print('iteration #{}'.format(it))

    # Update iceberg orientation and position.
    theta += omega * dt
    G = G + dh * dt
    G_os = G_os + dh*dt
    
    # Rotate and translate a copy of the original iceberg into its current.
    # position.
    iceberg = rotate_poly(iceberg0, theta)
    iceberg = iceberg + G
    iceberg_os = np.array( [ iceberg[i] for i in ext_pt] )
    iceberg_os = np.vstack( (iceberg_os, iceberg[0]))
    
    # Which vertices are submerged (have their y-coordinate negative)?
    submerged = (iceberg_os[:,1] <= 0)
    nsubmerged = sum(submerged)

    iceberg_in_water = True
    if nsubmerged in (0, 1):
        # The iceberg is in the air above the surface of the sea.
        B = None
        Adisplaced = 0
        alpha = 0
        iceberg_in_water = False

    if iceberg_in_water:
        # Apply some frictional forces which damp the motion in water.
        omega, dh = apply_friction(omega, dh)
        if nsubmerged == len(submerged):
            # The iceberg is fully submerged.
            displaced_water = iceberg_os
            Adisplaced = A_os
            # B = G
            B = get_cofm(displaced_water)
        else:
            displaced_water = get_displaced_water_poly(iceberg_os, submerged)

            # Area of the displaced water and position of the centre of buoyancy.
            Adisplaced = get_area(displaced_water)
            B = get_cofm(displaced_water)

    # Buoyant force due to the displaced water.
    Fb = np.array((0, rho_water * abs(Adisplaced) * g))

    if B is not None:
        # Vector from G to B
        r = B - G
        # Torque about G
        tau = np.cross(r, Fb)
        alpha = tau / Iz

    # Resultant force on the iceberg.
    F = Fg + Fb
    # Net linear acceleration.
    a = F / M

    ################################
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
    cofm_patch = plt.Circle(G, 0.2, fc='r')
    ax.add_patch(cofm_patch)
    
    # Indicate the position of the median
    med = get_median(iceberg)
    med_patch = plt.Circle(med, 0.2, fc='k')
    ax.add_patch(med_patch)
    
    # Indicate the position of the centre of mass outer shape.
    cofm_os_patch = plt.Circle( get_cofm(iceberg_os), 0.2, fc='g')
    ax.add_patch(cofm_os_patch)

    # Update the angular and linear velocities
    omega += alpha * dt + ( perturb*dt if it%100 == 0 else 0)
    dh = dh + a * dt

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.axis('equal')
    #print('\nMass: %.1f kg' %(M*300))
    # Plot the vertical symmetry axis
    symm_axis = plt.Rectangle((0, ymin), 0.05, 5*ymax, fc='#8858ff', ec='k')
    #ax.add_patch(symm_axis)

ani = animation.FuncAnimation(fig, update, 150, blit=False, interval=100, repeat=True)
plt.show()