#import sys
#sys.path.append('lib')


class Iterative:
    from geometry import Polyfunc
    from physics import Forces, Constant
    
    def __init__(self, dt, ax, omega, dh, G, G_os, A_os, theta, iceberg0, ext_pt, Fg, M):
        self.dt = dt
        self.omega = omega
        self.dh = dh
        self.G = G
        self.G_os = G_os
        self.A_os = A_os
        self.theta = theta
        self.iceberg0 = iceberg0
        self.ext_pt = ext_pt
        self.Fg = Fg
        self.M = M
        self.ax = ax
        self.B = B
        self.constants = self.Constant()
        self.rotate_poly = self.Polyfunc().rotate_poly
        self.apply_friction = self.Forces().apply_friction
        self.get_cofm = self.Polyfunc().get_cofm
        self.get_area = self.Polyfunc().get_area
        self.get_displaced_water_poly = self.Polyfunc().get_displaced_water_poly
        
    def update(self):
        import numpy as np
        # Update iceberg orientation and position.
        self.theta += self.omega * self.dt
        self.G = self.G + self.dh * self.dt
        self.G_os = self.G_os + self.dh * self.dt
        
        # Rotate and translate a copy of the original iceberg into its current.
        # position.
        iceberg = self.rotate_poly(self.iceberg0, self.theta)
        iceberg = iceberg + self.G
        iceberg_os = np.array( [ iceberg[i] for i in self.ext_pt] )
        iceberg_os = np.vstack( (iceberg_os, iceberg[0]))
        
        # Which vertices are submerged (have their y-coordinate negative)?
        submerged = (iceberg_os[:,1] <= 0)
        nsubmerged = sum(submerged)

        iceberg_in_water = True
        if nsubmerged in (0, 1):
            # The iceberg is in the air above the surface of the sea.
            self.B = None
            Adisplaced = 0
            alpha = 0
            iceberg_in_water = False

        if iceberg_in_water:
            # Apply some frictional forces which damp the motion in water.
            omega, dh = self.apply_friction(omega, dh)
            if nsubmerged == len(submerged):
                # The iceberg is fully submerged.
                displaced_water = iceberg_os
                Adisplaced = self.A_os
                # B = G
                B = self.get_cofm(displaced_water)
            else:
                displaced_water = self.get_displaced_water_poly(iceberg_os, submerged)

                # Area of the displaced water and position of the centre of buoyancy.
                Adisplaced = self.get_area(displaced_water)
                B = self.get_cofm(displaced_water)

        # Buoyant force due to the displaced water.
        Fb = np.array((0, self.constants.rho_water * abs(Adisplaced) * self.constants.G))

        if B is not None:
            # Vector from G to B
            r = B - self.G
            # Torque about G
            tau = np.cross(r, Fb)
            alpha = tau / Iz

        # Resultant force on the iceberg.
        self.F = self.Fg + Fb
        # Net linear acceleration.
        self.a = self.F / self.M
        
        # Update the angular and linear velocities
        omega += alpha * self.dt #+ ( perturb*dt if it%100 == 0 else 0)
        self.dh += self.a * self.dt
        
    def step(self, it):
        import matplotlib.pyplot as plt
        """Update the animation for iteration number it."""

        print('iteration #{}'.format(it))        

        self.update()
        
        # Now plot the scene for this frame of the animation.
        self.ax.clear()

        # Plot the sea patch
        sea_patch = plt.Rectangle((xmin, ymin), width, -ymin, fc='#8888ff')
        self.ax.add_patch(sea_patch)

        
        # The vessel itself, in its current orientation and position.
        poly_patch = plt.Polygon(iceberg, fc='#ddddff', ec='k')
        self.ax.add_patch(poly_patch)

        if self.B is not None:
            # Draw the submerged part of the vessel in a different colour.
            poly_patch = plt.Polygon(displaced_water, fc='#ffdddd', ec='k')
            self.ax.add_patch(poly_patch)

            # Indicate the position of the centre of buoyancy.
            bofm_patch = plt.Circle(B, 0.2, fc='b')
            self.ax.add_patch(bofm_patch)

        # Indicate the position of the centre of mass.
        cofm_patch = plt.Circle(G, 0.2, fc='r')
        self.ax.add_patch(cofm_patch)
        
        # Indicate the position of the centre of mass outer shape.
        cofm_os_patch = plt.Circle( get_cofm(iceberg_os), 0.2, fc='g')
        self.ax.add_patch(cofm_os_patch)

        self.ax.set_xlim(xmin, xmax)
        self.ax.set_ylim(ymin, ymax)
        self.ax.axis('equal')
        
        # Plot the vertical symmetry axis
        symm_axis = plt.Rectangle((0, ymin), 0.05, 5*ymax, fc='#8858ff', ec='k')
        self.ax.add_patch(symm_axis)
        
        
# metodo di eulero
def update(it):
    """Update the animation for iteration number it."""

    global omega, dh, G, theta

    print('iteration #{}'.format(it))

    # INTEGRATION
    # Update iceberg orientation and position.
    theta = theta + omega * dt
    G = G +  dh * dt
    ############
    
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
    Fb = np.array((0, constants.rho_water * abs(Adisplaced) * g))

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

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.axis('equal')
    #print('\nMass: %.1f kg' %(M*300))
    # Plot the vertical symmetry axis
    symm_axis = plt.Rectangle((0, ymin), 0.05, 5*ymax, fc='#8858ff', ec='k')
    #ax.add_patch(symm_axis)
    
    ####### INTEGRATION
    # Update the angular and linear velocities
    omega = omega + alpha * dt + ( perturb*dt if it%100 == 0 else 0)
    dh = dh + a * dt
#######