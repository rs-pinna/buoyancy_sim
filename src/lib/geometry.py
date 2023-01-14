import numpy as np

class Polyfunc:
    def __init__(self) -> None:
        pass
    
    def canonicalize_poly(self, xy):
        """Shift the (N+1,2) array of coordinates xy to start at minimum y."""
        #if get_area(xy) > 0:
        #    xy = xy[::-1]
        idx_ymin = xy[:,1].argmin()
        xy = np.roll(xy[:-1], -idx_ymin, axis=0)
        return np.vstack((xy, xy[0]))

    def rotate_poly(self, xy, theta):
        """Rotate the (N+1,2) array of coordinates xy by angle theta about (0,0).

        The rotation angle, theta, is in radians.

        """
        s, c = np.sin(theta), np.cos(theta)
        R = np.array(((c, -s), (s, c)))
        xyp = (R @ xy.T).T
        return self.canonicalize_poly(xyp)

    def get_area(self, xy):
        """Return the area of the polygon xy.

        xy is a (N+1,0) NumPy array defining the N polygon vertices, but repeating
        the first vertex as its last element. The "shoelace algorithm" is used.

        """

        x, y = xy.T
        return np.sum(x[:-1]*y[1:] - x[1:]*y[:-1]) / 2

    def get_cofm(self, xy, A=None):
        """Return the centre of mass of the polygon xy. 
        The centre of mass is the centroid of the polygon

        xy is a (N+1,0) NumPy array defining the N polygon vertices, but repeating
        the first vertex as its last element. If the polygon area is not passed
        in as A it is calculated. The polygon must have uniform density.

        """

        if A is None:
            A = self.get_area(xy)
        x, y = xy.T
        Cx = np.sum((x[:-1] + x[1:]) * (x[:-1]*y[1:] - x[1:]*y[:-1])) / 6 / A
        Cy = np.sum((y[:-1] + y[1:]) * (x[:-1]*y[1:] - x[1:]*y[:-1])) / 6 / A
        return np.array((Cx, Cy))

    def get_median(self, xy):
        """
        Return the median point of the geometry
        """
        x, y = xy.T
        Cx = (np.max(x) + np.min(x) )/2.
        Cy = (np.max(y) + np.min(y) )/2.
        
        return np.array((Cx, Cy))

    def get_zero_crossing(self, pts):  ###
        """Return the coordinates of the zero-crossing in pts.

        pts is a pair of (x, y) points, assumed to be joined by a straight line
        segment. This function returns the coordinates (x,0) at which this line
        crosses the y-axis (corresponding to sea-level in our model).

        """
        P0, P1 = pts
        x0, y0 = P0
        x1, y1 = P1
        if (x1-x0) == 0:
            return x1, 0
        m = (y1-y0)/(x1-x0)
        c = y1 - m*x1
        return -c/m, 0
    
    def get_displaced_water_poly(self, vessel, submerged=None):
        """Get the polygon for the submerged portion of the vessel.

        vessel is a (N+1,2) array of coordinates corresponding to the vessel's
        vertexes in its current position and orientation (the first vertex is
        repeated at the end of the array);
        submerged is a boolean array corresponding to the vertexes which are
        under water (<0); if not provided it is calculated.

        """

        if submerged is None:
            submerged = (vessel[:,1] <= 0)
        nsubmerged = sum(submerged)

        # Partially-submerged vessel: find where it enters the sea, i.e. which
        # edges cross zero. zc_idx holds the indexes of the vertices *before*
        # each zero-crossing edge.
        diff = np.diff(submerged)
        zc_idx = np.where(diff)[0]
        # Interpolate to find the coordinates of the zero crossing.
        ncrossings = len(zc_idx)
        # We're going to build a polygon for the shape of the displaced water,
        # i.e. the submerged part of the vessel.
        displaced_water = np.empty((nsubmerged + ncrossings, 2))
        # Loop over the points *before* each crossing in pairs. NB if the
        # vessel is partially submerged, len(zc_idx) is guaranteed to be even.
        assert not ncrossings % 2
        i = j  = 0
        for idx1, idx2 in zip(zc_idx[0::2], zc_idx[1::2]):
            # All the submerged vertices up to the upwards crossing.
            displaced_water[j:j+idx1-i+1] = vessel[i:idx1+1]
            # Work out where the crossing vertex should be and add it.
            c = self.get_zero_crossing(vessel[idx1:idx1+2])
            j += idx1 - i + 1
            displaced_water[j] = c
            j += 1

            # Now the downward crossing: all the unsubmerged vertices are
            # skipped, and an extra vertex at sea level is added.
            c = self.get_zero_crossing(vessel[idx2:idx2+2])
            displaced_water[j] = c
            j += 1
            i = idx2 + 1
        # Copy across any remaining submerged vertexes to displaced_water.
        displaced_water[j:] = vessel[i:]
        return displaced_water
    
    ###################################
    def get_B(self, vessel_os):
        # Which vertices are submerged (have their y-coordinate negative)?
        submerged = (vessel_os[:,1] <= 0)
        nsubmerged = sum(submerged)

        vessel_in_water = True
        if nsubmerged in (0, 1):
            # The vessel is in the air above the surface of the sea.
            B = None
            displaced_water = None
            Adisplaced = 0
            vessel_in_water = False

        if vessel_in_water:
            # Apply some frictional forces which damp the motion in water.
            if nsubmerged == len(submerged):
                # The vessel is fully submerged.
                displaced_water = vessel_os
            else:
                displaced_water = self.get_displaced_water_poly(vessel_os, submerged)
                # position of the centre of buoyancy.
            
            B = self.get_cofm(displaced_water)
            Adisplaced = self.get_area(displaced_water)
            
        return B, displaced_water, Adisplaced
        ###############################