import numpy as np
import pyvista as pv
import meshio


kawasaki_vol = pv.read("all_results_02100.vtu")
kawasaki_sf = pv.read("all_results_02100.vtp")

""" node type : 
0 : inflow 
1 : outflow
2 : walls 
3 : normal """


nodes = kawasaki_vol.point_data

print(nodes.keys(), kawasaki_vol.point_data.keys())
nodesID_vol = np.arange(kawasaki_vol.n_points)
nodesID_sf = np.arange(kawasaki_sf.n_points)
velocity = nodes['velocity']
pressure = nodes['pressure']

mask = np.linalg.norm(velocity, axis=1) == 0
walls = nodesID_vol[mask] # une première idée serait de penser que les noeuds de vitesse exactement nulle sont ceux situé sur les parois

nodes["NT"]= np.ones(len(nodesID_vol), dtype = int)*3

print (nodes["NT"])