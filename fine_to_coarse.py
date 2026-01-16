import meshio
import numpy as np
import os

def msh_to_vtu(msh_file, vtu_file):
        
    # Lire le fichier .msh
    mesh = meshio.read(msh_file)

    # Sauvegarder en VTK ou VTU
    mesh.write(vtu_file)

def vtu_to_stl(vtu_file, msh_file):
        
    # Lire le fichier .msh
    mesh = meshio.read(vtu_file)

    # Sauvegarder en VTK ou VTU
    mesh.write(msh_file)

#mesh = meshio.read("MHIF20_vol.vtu")

input_dir = r"C:\Users\jbuisson\TR-PDF\MSH"
output_dir = r"C:\Users\jbuisson\TR-PDF\Coarse"
os.makedirs(output_dir, exist_ok=True)

# Liste des STL
msh_files = [f for f in os.listdir(input_dir)]
msh_files.sort()

for msh in msh_files : 
    msh_path = os.path.join(input_dir, msh)
    base = os.path.splitext(msh)[0]
    vtu_path = os.path.join(output_dir, base + ".vtu")
    msh_to_vtu(msh_path, vtu_path)
