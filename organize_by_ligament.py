import os
import pandas as pd
import shutil

# === Paths ===
metadata_path = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/metadata.csv'
volumetric_data_dir = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/volumetric_data'

# === Load metadata ===
df = pd.read_csv(metadata_path)

# === Diagnosis code to folder name mapping ===
diagnosis_map = {
    0: "Healthy",
    1: "Partially_Injured",
    2: "Completely_Ruptured"
}

# === Create the destination folders ===
for folder in diagnosis_map.values():
    path = os.path.join(volumetric_data_dir, folder)
    os.makedirs(path, exist_ok=True)

# === Move each examId folder into the appropriate diagnosis folder ===
for _, row in df.iterrows():
    exam_id = str(row['examId'])
    diagnosis_code = int(row['aclDiagnosis'])

    # Skip if diagnosis is not in the map
    if diagnosis_code not in diagnosis_map:
        print(f"Skipping unknown diagnosis: {diagnosis_code} for exam {exam_id}")
        continue

    source_dir = os.path.join(volumetric_data_dir, exam_id)
    dest_dir = os.path.join(volumetric_data_dir, diagnosis_map[diagnosis_code], exam_id)

    if os.path.exists(source_dir) and not os.path.exists(dest_dir):
        shutil.move(source_dir, dest_dir)
        print(f"Moved {exam_id} → {diagnosis_map[diagnosis_code]}/")
    else:
        print(f"Skipped {exam_id} (already moved or folder missing)")

