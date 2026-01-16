import zipfile
import tempfile
import pyvista as pv
import shutil
from pathlib import Path
from create_NT.node_type import create_NT, add_fields 

# dossier contenant les 33 ZIP
ZIP_DIR = Path("Justine-KD_data")
OUT_DIR = Path("Cas_NT")
OUT_DIR.mkdir(exist_ok=True)

for zip_path in ZIP_DIR.glob("*.zip"):

    case_name = zip_path.stem


    print(f"\n=== Traitement du cas {case_name} ===")
    case_out_dir = OUT_DIR / case_name
    case_out_dir.mkdir(exist_ok=True)


    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # 1. Dézip
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(tmpdir)

        # 2. Trouver VTUs / VTPs automatiquement
        vtus = list(tmpdir.rglob("*.vtu"))
        vtps = list(tmpdir.rglob("*.vtp"))

        if len(vtps) == 0 or len(vtus) == 0:
            print(f"⚠️ {case_name} ignoré (pas de VTU ou VTP)")
            continue
        
        #2.5 isoler le premier couple VTU/VTP sur lequel on va déterminer les NT
        vtp_ref = vtps[0]
        vtu_ref = vtus[0]

        # 3. Ajouter X,Y,Z
        vtu_fields = tmpdir / f"{vtu_ref.stem}_xyz.vtu"
        vtp_fields = tmpdir / f"{vtp_ref.stem}_xyz.vtp"

        add_fields(vtu_ref, vtu_fields)
        add_fields(vtp_ref, vtp_fields)

        # 4. Lancer create_NT
        NT_vol = create_NT(vtu_fields, vtp_fields)

       # 5. Ajouter NT à TOUS les VTU
        for vtu in vtus:
            mesh = pv.read(vtu)

            if mesh.n_points != len(NT_vol):
                print(f"⚠️ {vtu.name} ignoré (nombre de points différent)")
                continue

            mesh.point_data["NodeType"] = NT_vol

            out_file = case_out_dir / f"{case_name}_{vtu.stem}_NT.vtu"
            mesh.save(out_file)

        print(f"✅ {case_name} traité") 

print("\n✅ Tous les cas ont été traités")
