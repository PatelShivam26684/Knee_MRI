import os
import pickle
import numpy as np
import matplotlib.pyplot as plt

# paths — adjust as needed
volumetric_data_dir = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/volumetric_data'
metadata_csv_path = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/metadata.csv'

# load metadata exactly as before
metadata = np.genfromtxt(
    metadata_csv_path, delimiter=',', names=True,
    dtype='i4,i4,i4,i4,i4,i4,i4,i4,i4,i4,U20'
)
print('Column names:', metadata.dtype.names)

# keep track so you only process each .pck once (metadata may list it multiple times)
processed = set()

for exam in metadata:
    vol_file = exam['volumeFilename']
    if vol_file in processed:
        continue
    processed.add(vol_file)

    # find the .pck anywhere under your root
    pck_path = None
    for root, _, files in os.walk(volumetric_data_dir):
        if vol_file in files:
            pck_path = os.path.join(root, vol_file)
            break
    if pck_path is None:
        print(f"⚠️  {vol_file} not found, skipping.")
        continue

    # prepare output folder
    stem       = os.path.splitext(vol_file)[0]
    out_folder = os.path.join(os.path.dirname(pck_path), f"{stem}_png_images")
    if os.path.exists(out_folder):
        print(f"🔄  Already done: {stem}, skipping.")
        continue
    os.makedirs(out_folder)

    # load and save every slice
    with open(pck_path, 'rb') as f:
        volume = pickle.load(f)
    print(f"\n▶️  Converting {vol_file}  →  {volume.shape[0]} slices")

    for z in range(volume.shape[0]):
        slice_img = volume[z, :, :]
        out_path  = os.path.join(out_folder, f"slice_{z}.png")
        plt.imsave(out_path, slice_img, cmap='gray')

    print(f"✅  Saved all slices to {out_folder}")
