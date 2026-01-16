import meshio
import pyvista as pv
import shutil
import os

from tempfile import NamedTemporaryFile
from tqdm import tqdm
from typing import List


# Definitelty not the best way to do this, but works
def from_pyvista(pv_mesh: pv.UnstructuredGrid) -> meshio.Mesh:
    f = NamedTemporaryFile()
    pv.save_meshio(filename=f"{f.name}.vtu", mesh=pv_mesh)
    mesh = meshio.read(f"{f.name}.vtu")
    f.close()
    return mesh


def xdmf_to_meshes(xdmf_file_path: str, verbose: bool = False) -> List[meshio.Mesh]:
    """
    Returns meshio mesh objects for every timestep in an XDMF archive file.
    """
    reader = meshio.xdmf.TimeSeriesReader(xdmf_file_path)
    points, cells = reader.read_points_cells()
    meshes = []
    for i in tqdm(range(reader.num_steps), desc='Extracting meshes from XDMF file', disable=not verbose):
        time, point_data, cell_data, _ = reader.read_data(i)
        mesh = meshio.Mesh(points, cells, point_data=point_data, cell_data=cell_data)
        meshes.append(mesh)
    return meshes


def meshes_to_xdmf(filename: str, meshes: List[meshio.Mesh], timestep=1, verbose: bool = False) -> None:
    """
    Writes a time series of meshes (same points and cells) into XDMF/HDF5 format.
    The function will write two files: 'filename.xdmf' and 'filename.h5'.

    filename: chosen name for the archive files.
    meshes: List of meshes to compress, they need to share their cells and points.
    timestep: Timestep betwwen two frames.
    """

    if isinstance(meshes[0], pv.UnstructuredGrid):
        meshes = [from_pyvista(pv_mesh) for pv_mesh in meshes]

    points = meshes[0].points
    cells = meshes[0].cells

    filename = os.path.splitext(filename)[0]
    h5_filename = f"{filename}.h5"
    xdmf_filename = f"{filename}.xdmf"

    # Open the TimeSeriesWriter for HDF5
    with meshio.xdmf.TimeSeriesWriter(xdmf_filename) as writer:
        # Write the mesh (points and cells) once
        writer.write_points_cells(points, cells)

        # Loop through time steps and write data
        t = 0
        for mesh in tqdm(meshes, desc='Compressing mesh into XDMF files', disable=not verbose):
            point_data = mesh.point_data
            cell_data = mesh.cell_data
            writer.write_data(t, point_data=point_data, cell_data=cell_data)
            t += timestep

    # The H5 archive is systematically created in cwd with the original meshio library
    if os.path.exists(os.path.join(os.getcwd(), os.path.split(h5_filename)[1])):
        shutil.move(src=os.path.join(os.getcwd(), os.path.split(h5_filename)[1]), dst=h5_filename)
    print(f"Time series written to {xdmf_filename} and {h5_filename}")
