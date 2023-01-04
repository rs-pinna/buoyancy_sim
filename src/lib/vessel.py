class Hull(object):
    def __init__(self):
        self.h = 10.
        self.w = 10.
        self.l = 1.
        self.t = 0.1
        self.rho = 10.
    
    def area_ov(self):
        # area overall
        return self.h * self.w
    
    def volume_ov(self):
        return self.h * self.w * self.l
    
    def mass(self):
        V_mat = self.volume_ov() - (self.h-self.t) * (self.w-self.t) * (self.l-self.t)
        return V_mat*self.rho  # kg
    
    def rel_CM(self):
        import numpy as np
        return np.array( [self.h/2., self.w/2., self.l/2.] )
        
           
    
    