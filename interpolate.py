
import meshio
import numpy as np
import os
from scipy.interpolate import griddata
from tqdm import tqdm
from typing import List, Union


def interpolate_over_mesh(mesh_file: Union[str, meshio.Mesh],
                          field_names: Union[str, List[str]],
                          value_meshes: Union[List[str], List[meshio.Mesh]],
                          out_path: str = None,
                          out_filename: str = None,
                          new_field_names: List[str] = None,
                          scaling_factor: float = 1,
                          methods: Union[str, List[str]] = 'nearest',
                          fill_value: float = 0.0,
                          verbose: bool = True) -> List[meshio.Mesh]:
    """
    Gather values from a vtu and interpolate these values on a defined mesh.

    Args:
        mesh_file : File (vtu or vtk) containing the mesh we interpolate values on.
        value_meshes : List of paths to meshes, or meshes with the values we want to extract.
        field_name : Field name for the values we consider from the mesh.
        new_field_name : Optional, name for the interpolated field if changing.
        out_path : Optionnal, path to the output directory. If None, the meshes aren't saved.
        out_filename : Filename to iterate over for output files.
        scaling_factor : Factor to scale the value mesh coordinates and the values.
        methods : Interpolation method, between 'nearest' and 'linear', for each field.
    Returns:
        List of new interpolated meshes.
    """
    # Handle the possibility that methods is a single method
    if type(methods) is str:
        methods = [methods]*len(field_names)

    if type(mesh_file) is str:
        mesh_file = meshio.read(mesh_file)
    # We open all the meshes at once, might be a problem
    if type(value_meshes[0]) is str:
        meshes = []
        for value_mesh in value_meshes: 
            reader = meshio.xdmf.TimeSeriesReader(value_mesh)
            points, cells = reader.read_points_cells()
            for i in tqdm(range(reader.num_steps), desc='Extracting meshes from XDMF file', disable=not verbose):
                time, point_data, cell_data, _ = reader.read_data(i)
                mesh = meshio.Mesh(points, cells, point_data=point_data, cell_data=cell_data)
                meshes.append(mesh)
        value_meshes = meshes
            
        field_names = [field_names]
    if new_field_names is None:
        new_field_names = field_names
    if (out_path and not out_filename) or (not out_path and out_filename):
        raise ValueError("To save the interpolated meshes, need both 'out_path' and 'out_filename' arguments.")

    out_meshes = []
    for i, value_mesh in enumerate(tqdm(value_meshes, ncols=50, desc='Interpolating over mesh', disable=not verbose)):
        value_points = value_mesh.points*scaling_factor
        out_mesh = mesh_file.copy()
        out_mesh.point_data = dict()

        for field, new_field, method in zip(field_names, new_field_names, methods):
            value_data = value_mesh.point_data[field]*scaling_factor
            interpolation = griddata(points=value_points,
                                     values=value_data,
                                     xi=out_mesh.points,
                                     method=method,
                                     fill_value=fill_value)
            out_mesh.point_data[new_field] = interpolation

        if out_path:
            out_mesh.write(os.path.join(out_path, f"{out_filename}_{i:05d}.vtu"), binary=False)
        out_meshes.append(out_mesh)
    return out_meshes

output_dir = r"C:\Users\jbuisson\TR-PDF\Coarse_v"



os.makedirs(output_dir, exist_ok=True)

interpolate_over_mesh(r"C:\Users\jbuisson\TR-PDF\Coarse\MHIF20.vtu", ["velocity"], [r"C:\Users\jbuisson\TR-PDF\Cas_h5_xdmf\MHIF20.xdmf"], out_filename="MHIF20_v", out_path=output_dir)
def interpolate_over_time(files: List[str],
                          timestamps: List[float],
                          field_name: str,
                          out_path: str,
                          out_filename: str,
                          timestep: float = None,
                          num: int = None) -> None:
    """
    Create a linear time interpolation on meshes. The meshes need to be the same
    as interpolation is done vertices-wise.

    files : List of vtu files.
    timestamps : Timestamps for the vtu files.
    field_name : Field name for the values we consider from the mesh.
    out_path : Path to the output directory.
    out_filename : Filename to iterate over for output files.
    timestep : Timestep between interpolated timeframes; if None, num needed.
    num : Number of interpolated timeframes; if None, timestep needed.
    """
    if (timestep is None and num is None) or (timestep is not None and num is not None):
        raise ValueError("Exactly one of 'timestep' and 'num' is needed.")

    files.sort()
    if len(files) != len(timestamps):
        raise ValueError(f"{len(files)} files for {len(timestamps)} time values; need to be the same length.")

    if timestep is not None:
        num = int((timestamps[-1]-timestamps[0])//timestep)

    interpolation_times = [timestamps[0] + timestep*i for i in range(num)]
    meshes = [meshio.read(filename=f) for f in files]
    point_values = np.array([mesh.point_data[field_name] for mesh in meshes])

    # Interpolate in time to create new point data
    mesh_size = point_values.shape[1]
    interp_point_values = np.zeros((len(interpolation_times), mesh_size, 3))
    print("Interpolating over time...")
    for n in tqdm(range(mesh_size), ncols=50):
        # Looping over vertices.
        # TODO: use scipy interpolate to have different interpolation methods
        point_interpolation = np.transpose([np.interp(interpolation_times,
                                                      timestamps, point_values[:, n, j]) for j in range(3)])
        interp_point_values[:, n, :] = point_interpolation
    print("Writing files")
    for i in tqdm(range(len(interpolation_times)), ncols=50):
        # TODO: add timestamp to the vtus
        out_mesh = meshio.read(files[0])
        out_mesh.point_data[field_name] = interp_point_values[i]
        out_mesh.write(os.path.join(out_path, f"{out_filename}_{i:05d}.vtu"), binary=False)
