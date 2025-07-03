import os
from collections import defaultdict

# Root directory
volumetric_data_dir = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/volumetric_data'

# Diagnosis folders
diagnosis_groups = ['Healthy', 'Partially_Injured', 'Completely_Ruptured']

# Track examIds with multiple series
multi_series_by_group = defaultdict(list)

for group in diagnosis_groups:
    group_path = os.path.join(volumetric_data_dir, group)
    if not os.path.isdir(group_path):
        continue

    count = 0
    for exam_id in os.listdir(group_path):
        exam_path = os.path.join(group_path, exam_id)
        if not os.path.isdir(exam_path):
            continue

        # Count subdirectories in this exam_id folder (i.e., series folders)
        subdirs = [d for d in os.listdir(exam_path)
                   if os.path.isdir(os.path.join(exam_path, d))]
        count+=1

        print(f"{count}: subdirectories for exam {exam_id}: {subdirs} in group {group_path}")

        if len(subdirs) > 1:
            multi_series_by_group[group].append(exam_id)

# Print results
total_count = 0
for group, exam_ids in multi_series_by_group.items():
    print(f"\n📂 {group}: {len(exam_ids)} examId folders have >1 series folders")
    for eid in exam_ids:
        print(f" - {eid}")
    total_count += len(exam_ids)

print(f"\n✅ Total examId folders with multiple series: {total_count}")
