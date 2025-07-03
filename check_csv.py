import pandas as pd

# Load the metadata CSV
metadata_path = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/metadata.csv'
df = pd.read_csv(metadata_path)

# Count unique .pck files per examId
grouped = df.groupby('examId')['volumeFilename'].nunique()

# Filter examIds with more than one unique volume file
multiple_series_exam_ids = grouped[grouped > 1]

# Print the result
print("Exam IDs with multiple .pck files (i.e., multiple series):")
print(multiple_series_exam_ids)
