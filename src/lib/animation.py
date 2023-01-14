import numpy as np
import matplotlib.pyplot as plt

import sys
sys.path.append('src')
from lib.geometry import Polyfunc
from lib.physics import Constant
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
constants = Constant()
#########################


class Frame:
    def __init__(self, xmin, xmax, ymin, ymax, Fg, vessel0, ext_pt, G_sol, theta_sol):
        # Set up the figure
        self.xmin = xmin
        self.xmax = xmax
        self.ymin = ymin
        self.ymax = ymax
        self.fig, self.ax = plt.subplots()
        self.ax.set_xlim(xmin, xmax)
        self.ax.set_ylim(ymin, ymax)
        # We would prefer equal distances in the x- and y-directions to look the same.
        self.ax.axis('equal')
        
        ## case variables
        self.Fg = Fg
        self.vessel0 = vessel0
        self.G_sol = G_sol
        self.theta_sol = theta_sol
        self.ext_pt = ext_pt
        self.G = constants.G
        
        
    def update_plot(self, it):
        """
        Function that define the plot to show for each iteration 'it' 

        Parameters
        ----------
        it : _type_
            _description_
        """
        
        print('iteration #{}'.format(it))
        
        #### select the data of the current frame, from the solution dataset
        G_= self.G_sol[it]              
        theta_ = self.theta_sol[it]
        width = self.xmax - self.xmin
        ax = self.ax
        # Now plot the scene for this frame of the animation.
        ax.clear()
        ax.set_xlim(self.xmin, self.xmax)
        ax.set_ylim(self.ymin, self.ymax)
        ax.axis('equal')
        ####
        
        # Rotate and translate a copy of the original vessel into its current.
        # position.
        vessel = rotate_poly( self.vessel0, theta_) + G_
        vessel_os = np.array( [ vessel[i] for i in self.ext_pt] )
        vessel_os = np.vstack( (vessel_os, vessel[0]))
        B, displaced_water, Adisplaced = get_B(vessel_os)
        Fb = np.array((0, constants.rho_water * abs(Adisplaced) * self.G))  # Forza galleggiamento
        #####

        # Plot the sea patch
        sea_patch = plt.Rectangle((self.xmin, self.ymin), width, -self.ymin, fc='#8888ff')
        ax.add_patch(sea_patch)

        # The vessel itself, in its current orientation and position.
        poly_patch = plt.Polygon(vessel, fc='#ddddff', ec='k')
        ax.add_patch(poly_patch)

        if B is not None:
            # Draw the submerged part of the vessel in a different colour.
            poly_patch = plt.Polygon(displaced_water, fc='#ffdddd', ec='k', alpha=0.5)
            ax.add_patch(poly_patch)

            # Indicate the position of the centre of buoyancy.
            bofm_patch = plt.Circle(B, 0.3, fc='b', label='buoyance')
            ax.add_patch(bofm_patch)
            
            # Indicate the position of the centre of mass.
            bofm_patch2 = plt.Arrow(B[0], B[1], Fb[0], 0.001*Fb[1], fc='b')
            ax.add_patch(bofm_patch2)
            
            
        # Indicate the position of the centre of mass.
        cofm_patch = plt.Circle(G_, 0.3, fc='r', label='gravity')
        ax.add_patch(cofm_patch)
        
        # Indicate the gravity vector from the centre of mass.
        cofm_patch2 = plt.Arrow(G_[0], G_[1], self.Fg[0], 0.001*self.Fg[1], fc='r')
        ax.add_patch(cofm_patch2)
        
        # Indicate the position of the median of the ship
        med = get_median(vessel)
        med_patch = plt.Circle(med, 0.3, fc='k')
        ax.add_patch(med_patch)
        
        # Indicate the position of the centre of mass outer shape.
        cofm_os_patch = plt.Circle( get_cofm(vessel_os), 0.3, fc='g')
        ax.add_patch(cofm_os_patch)
        
        # Plot the vertical symmetry axis
        symm_axis = plt.Rectangle((0, self.ymin), 0.05, 5*self.ymax, fc='#8858ff', ec='k', alpha=0.2)
        ax.add_patch(symm_axis)
        ax.legend(loc='upper right')
        ########################################################