#!/usr/bin/python
# -*- coding: iso-8859-15 -*-

import numpy as np
from astropy import units as u
import matplotlib.pyplot as plt

# backend="rusilo": PyPion's own reader; without it, the Silo python
# module is used (it must be on the python path)
from pypion.ReadData import ReadData

data_path='/Users/jm/Documents/CODE/pion-dev/test/problems/Wind2D/'
# one file with all levels (PION since 3.0.0-dev.2); for older snapshots
# give a list of the files of all levels (..._level00_..., _level01_, ...)
files = data_path+'Wind2D_HD_l3n0128_0000.00009216.silo'

read_data = ReadData(files, backend="rusilo")
param = 'Density'
data = read_data.get_2Darray(param)
density = data['data']
lim_max = data['max_extents'] * u.cm
lim_min = data['min_extents'] * u.cm
sim_time = (data['sim_time']*u.s).to(u.Myr)

fig = plt.figure()
for i in range(len(density)):
  log_data = np.log10(density[i])
  plt.xlim(lim_min[0][0].value, lim_max[0][0].value)
  plt.ylim(lim_min[0][1].value, lim_max[0][1].value)
  im1 = plt.imshow(log_data, interpolation='nearest', cmap="viridis",
      extent=[lim_min[i][0].value, lim_max[i][0].value,
      lim_min[i][1].value, lim_max[i][1].value],
      origin='lower', vmax=-22, vmin=-27)

plt.title('Time = %5.5f Myr' % sim_time.value)
plt.show()
#plt.savefig("bowshock2D_test.png",bbox_inches="tight")



