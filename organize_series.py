import os
import pandas as pd
import shutil

# Paths
metadata_csv = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/metadata.csv'
volumetric_data_dir = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/volumetric_data'

# Load metadata
df = pd.read_csv(metadata_csv)

# Group files by examId
grouped = df.groupby('examId')['volumeFilename'].unique()

# For each examId, create a directory and move the relevant .pck files
for exam_id, files in grouped.items():
    exam_dir = os.path.join(volumetric_data_dir, str(exam_id))
    os.makedirs(exam_dir, exist_ok=True)

    for fname in files:
        src = os.path.join(volumetric_data_dir, fname)
        dst = os.path.join(exam_dir, fname)

        # Move only if the source file exists and hasn't been moved already
        if os.path.exists(src):
            shutil.move(src, dst)
            print(f"Moved {fname} to {exam_dir}")
        else:
            print(f"Warning: {fname} not found in {volumetric_data_dir}")

