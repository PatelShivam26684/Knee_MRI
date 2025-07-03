import os
import shutil

# Path to your volumetric data root directory
volumetric_data_dir = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/volumetric_data'

# Names of the diagnosis folders
diagnosis_folders = ['Healthy', 'Partially_Injured', 'Completely_Ruptured']

# Number of examId folders to keep in each
keep_limit = 60

for folder in diagnosis_folders:
    diagnosis_path = os.path.join(volumetric_data_dir, folder)

    # Get list of examId directories in this folder
    all_exam_dirs = [d for d in os.listdir(diagnosis_path)
                     if os.path.isdir(os.path.join(diagnosis_path, d))]

    # Sort to ensure consistency before truncating
    all_exam_dirs.sort()

    # Keep the first N, delete the rest
    to_delete = all_exam_dirs[keep_limit:]

    for exam_dir in to_delete:
        full_path = os.path.join(diagnosis_path, exam_dir)
        shutil.rmtree(full_path)
        print(f"Deleted {full_path}")
