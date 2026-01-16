import gmsh
import os

# Dossiers
input_dir = r"C:\Users\jbuisson\STL"
output_dir = r"C:\Users\jbuisson\TR-PDF\MSH"
os.makedirs(output_dir, exist_ok=True)

# Liste des STL
stl_files = [f for f in os.listdir(input_dir)]
stl_files.sort()

print(len(stl_files))

for stl_file in stl_files:
    print(f"Processing {stl_file}...")
    stl_path = os.path.join(input_dir, stl_file)
    
    gmsh.initialize()
    gmsh.model.add("volume_from_stl")

    # 1️⃣ Importer le STL
    gmsh.merge(stl_path)

    # 2️⃣ Créer un volume à partir de la surface STL
    # Cette fonction fonctionne seulement si STL est fermée
    surfaces = gmsh.model.getEntities(dim=2)
    surface_tags = [s[1] for s in surfaces]
    
    # Créer le volume
    gmsh.model.geo.addSurfaceLoop(surface_tags, 1)
    gmsh.model.geo.addVolume([1])

    gmsh.model.geo.synchronize()

    # 3️⃣ Paramètres de maillage
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", 0.5)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", 1.0)
    gmsh.model.mesh.generate(3)  # 3D → volume tétra

    # 4️⃣ Sauvegarder le fichier .msh
    base = os.path.splitext(stl_file)[0]
    msh_path = os.path.join(output_dir, base + ".msh")
    gmsh.write(msh_path)
    print(f"  → Saved: {msh_path}")

    gmsh.finalize()

print("All STL processed and meshed.")
