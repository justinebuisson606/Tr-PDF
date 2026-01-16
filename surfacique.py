from paraview.simple import *
import os

# Dossier contenant les 33 fichiers
input_dir = r"C:\Users\jbuisson\TR-PDF\Cas_h5_xdmf"
output_dir = r"C:\Users\jbuisson\TR-PDF\STL"

os.makedirs(output_dir, exist_ok=True)

# Liste des fichiers (ex: .xdmf)
files = sorted([
    f for f in os.listdir(input_dir)
    if f.endswith(".xdmf")
])
print()
print(f"Found {len(files)} files")

for fname in files:
    print(f"Processing {fname}")
    fullpath = os.path.join(input_dir, fname)

    # 1. Lire le fichier
    mesh = XDMFReader(FileNames=[fullpath])
    UpdatePipeline()

    # 2. Extract Surface
    surf = ExtractSurface(Input=mesh)
    UpdatePipeline()

    # 3. Triangulate
    tri = Triangulate(Input=surf)
    UpdatePipeline()

    # 4. Export STL
    base = os.path.splitext(fname)[0]
    stl_path = os.path.join(output_dir, base + ".stl")

    SaveData(
        stl_path,
        proxy=tri,
        FileType="Binary"  # ou "ASCII"
    )

    # Nettoyage mémoire
    Delete(tri)
    Delete(surf)
    Delete(mesh)
    del tri, surf, mesh
    print(f"STL créé pour cas : {fname}")
print("All STL exported.")
