import os
import pickle
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patch

# --- Paths ---
volumetric_data_dir = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/volumetric_data'
metadata_csv_path = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/metadata.csv'

# --- Load metadata ---
metadata = np.genfromtxt(metadata_csv_path, delimiter=',', names=True,
    dtype='i4,i4,i4,i4,i4,i4,i4,i4,i4,i4,U20')

print('Column names:', metadata.dtype.names)

# Track which .pck files have already been processed
processed = set()

# --- Loop through each metadata row ---
for exam in metadata:
    exam_id  = str(exam['examId'])
    vol_file = exam['volumeFilename']

    if vol_file in processed:
        continue
    processed.add(vol_file)

    # --- Find the .pck file ---
    found_pck = None
    for root, _, files in os.walk(volumetric_data_dir):
        if vol_file in files:
            found_pck = os.path.join(root, vol_file)
            break

    if not found_pck:
        print(f"⚠️  Skipping {vol_file}: file not found.")
        continue

    # --- Create ROI image output folder ---
    vol_stem = os.path.splitext(vol_file)[0]
    roi_output_dir = os.path.join(os.path.dirname(found_pck), f"{vol_stem}_png_images_ROI")

    if os.path.exists(roi_output_dir):
        print(f"🔄  Already processed: {roi_output_dir}, skipping.")
        continue
    os.makedirs(roi_output_dir)

    # --- Load volume ---
    with open(found_pck, 'rb') as f:
        volumetric_data = pickle.load(f)

    print(f"\n▶️  Processing {vol_file} → {volumetric_data.shape[0]} slices with ROI overlay")

    # --- Extract ROI info from metadata ---
    z_start = exam['roiZ']
    depth   = exam['roiDepth']
    x, y, w, h = [exam[attr] for attr in ['roiX', 'roiY', 'roiWidth', 'roiHeight']]

    for z in range(z_start, z_start + depth):
        if z >= volumetric_data.shape[0]:
            continue  # avoid out-of-bounds

        slice_img = volumetric_data[z, :, :]
        roi       = slice_img[y:y+h, x:x+w]

        # --- Plot full slice with ROI box + cropped ROI ---
        fig = plt.figure(figsize=(8, 4))
        ax1 = plt.subplot2grid((1, 4), (0, 0), colspan=3)
        ax1.imshow(slice_img, cmap='gray')
        ax1.add_patch(patch.Rectangle((x, y), w, h, fill=False, color='red', linewidth=2))
        ax1.axis('off')

        ax2 = plt.subplot2grid((1, 4), (0, 3))
        ax2.imshow(roi, cmap='gray')
        ax2.axis('off')

        output_path = os.path.join(roi_output_dir, f"slice_{z}.png")
        plt.savefig(output_path, bbox_inches='tight', pad_inches=0)
        plt.close(fig)

    print(f"✅  Saved ROI-overlaid slices to: {roi_output_dir}")

