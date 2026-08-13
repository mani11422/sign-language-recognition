import h5py

def print_structure(name, obj):
    if isinstance(obj, h5py.Dataset):
        print(f"Dataset: {name}, shape: {obj.shape}, dtype: {obj.dtype}")

with h5py.File('project code/ASLModel.h5', 'r') as f:
    f.visititems(print_structure)
