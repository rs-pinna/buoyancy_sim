##################### EXAMPLE
########## import your library
import sys
sys.path.append('src')
import numpy as np
import time
import matplotlib.pyplot as plt
from lib.multiply import Multiplication
from lib.physics import Gravity, Buoy
from lib.vessel import Hull

# Instantiate a Multiplication object with multiplier 2
multiplication = Multiplication(2)

# Call the multiply method by 5
print(multiplication.multiply(8))

############
##########################

hull = Hull()
gravity = Gravity(hull.mass())
buoy = Buoy(hull.volume_ov())
net_force = buoy.force() + gravity.force() 
#print(buoy.force())
#print(gravity.force())
#print(net_force)

cm_0 = hull.rel_CM()
cm = [5,5,-5]
v = 0.001
dt=0.01

fig = plt.figure()
for t in np.arange(0,10,dt):
    if (cm[2]-5) < 0:
        sub_h = np.min( [ 10, -(cm[2]-5) ] )
    else:
        sub_h = 0
    buoy = Buoy( sub_h*10*1 ) 
    net_force = buoy.force() + gravity.force() - 10*np.sign(v+1e-3)*(v**2)
    v += (net_force/hull.mass() )*dt
    cm += v*dt
    
    print(t)
    print('force: ', net_force)
    print('vel: ', v)
    print('CM: ', cm)
    print('##########')
    time.sleep(0.001)
    plt.scatter(t, cm[2])
    
plt.show()