import pickle
import os
import numpy as np
import matplotlib.pyplot as plt

# directory where the volumetric data is located
volumetric_data_dir = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/volumetric_data'

# path to metadata csv file
metadata_csv_path = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/metadata.csv'

# load metadata using pandas for convenience
import pandas as pd

metadata = pd.read_csv(metadata_csv_path)

# Set the examId you want to visualize
target_exam_id = 329637

# Filter metadata for that examId
exam_rows = metadata[metadata['examId'] == target_exam_id]

# Assume all rows share the same volumeFilename for this examId
volume_filename = exam_rows.iloc[0]['volumeFilename']
volume_path = os.path.join(volumetric_data_dir, volume_filename)

# Load the full 3D MRI scan (volumetric data)
with open(volume_path, 'rb') as f:
    volumetric_data = pickle.load(f)

print(f'Loaded volume shape: {volumetric_data.shape} (Z, H, W)')

# Loop through all slices (Z-axis) and display each one
for z in range(volumetric_data.shape[0]):
    slice_img = volumetric_data[z, :, :]

    plt.figure()
    plt.title(f'Slice {z}')
    plt.imshow(slice_img, cmap='gray')
    plt.axis('off')
    plt.show()
