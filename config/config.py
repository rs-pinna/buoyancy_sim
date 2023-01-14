import sys
sys.path.append('src')
#from lib.vessel import Hull_lat, Hull_long

class Parameters():
    def __init__(self):
        self.poly, self.ext_pt = Hull_lat().shape()     # Scelgo il tipo di sezione da simulare, trasversale o longitudinale
                
        self.dict = {
            'poly' : self.poly ,
            'ext_pt' : self.ext_pt,
            'xmin' : -50,
            'xmax' : 50,
            'ymin' : -30,
            'ymax' : 10,
            'perturb_h' : 2.** 13,                  # perturbation amplitude
            'perturb_v' : (2.** -4) * (2*3.1416),   # perturbation frequency
            'perturb_linear': 1,
            'perturb_angular': 1,  
            'start_h' : 30. ,
            'start_theta' : 0.1, 
            'dt' : 0.1,
            't_span' : [0,200],
            'lin_frict' : 1,
            'ang_frict' : 0.01    
            
        }
        
class Hull_lat:
    ########### Modello della sezione trasversale
    ########### definizione scafo, 14 punti
    def __init__(self):
        self.d1 = 15  # mezza larghezza sezione alta
        self.d2 = 15     # mezza larghezza sezione waterline  
        self.d3 = self.d2-5   # mezza larghezza sezione chiglia
        self.h1 = 1.6*(2*self.d1)    # altezza punto piu alto
        self.h2 = 15            # altezza sezione waterline
        self.h3 = 5            # altezza sezione chiglia
        self.h4 = -5            # altezza centro della chiglia
        self.tk1 = 0.2        # spessore scafo opera morta
        self.tk2 = 1.             # spessore scafo stagno

    # deve avere una chiglia triqngolare con punto più basso a (0,0)
    def shape(self): 
        poly = [(0,self.h4), (-self.d3,self.h3), (-self.d2, self.h2), (-self.d1,self.h1), (-self.d1+self.tk1,self.h1), 
                (-self.d2+self.tk1, self.h2-self.tk1), (-self.d3+self.tk2,self.h3+self.tk2), 
            (0,self.h4+self.tk2), (self.d3-self.tk2,self.h3+self.tk2), (self.d2-self.tk1, self.h2-self.tk1), 
            (self.d1-self.tk1,self.h1), (self.d1,self.h1), (self.d2,self.h2),(self.d3,self.h3) ] 
        ext_pt = [0, 1, 2, 3, 11, 12, 13]  # position of the tuples that identifies watertight outer shape
    
        return poly, ext_pt
    

class Hull_long:
    ########### Modello della sezione longitudinale
    ########### definizione scafo, 12 punti
    def __init__(self):
        self.d1 = 60            # mezza larghezza sezione alta
        self.d2 = 40            # mezza larghezza sezione waterline  
        self.h1 = 50    # altezza punto piu alto
        self.h2 = 0            # altezza sezione waterline
        self.h3 = -16            # altezza sezione chiglia
        self.tk1 = 0.2         # spessore scafo opera morta
        self.tk2 = 1             # spessore scafo stagno

    # deve avere una chiglia triqngolare con punto più basso a (0,0)
    def shape(self): 
        poly = [(-self.d1,-self.h1/1.5), (-self.d1,self.h1), (-self.d1 + self.tk1, self.h1), (-self.d1 + self.tk1, self.h3 + self.tk2),
                (self.d1-self.tk2, self.h3+self.tk2), 
                (self.d1-self.tk2, self.h2), (self.d2-self.tk2, self.h2), (self.d1 - self.tk1, self.h1),
             (self.d1,self.h1), (self.d2, self.h2+self.tk2), (self.d1, self.h2+self.tk2),
             (self.d1, self.h3), (-self.d1 + self.tk1, self.h3)]
        ext_pt = [0, 1, 8, 9, 10,11,12]  # position of the tuples that identifies watertight outer shape
    
        return poly, ext_pt