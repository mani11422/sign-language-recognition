import h5py

with h5py.File('project code/ASLModel.h5', 'r') as f:
    print("Keys in h5 file:", list(f.keys()))
    if 'model_weights' in f:
        print("Model weights keys:", list(f['model_weights'].keys()))
        for k in f['model_weights'].keys():
            print(f"Layer {k}:", list(f['model_weights'][k].keys()))
