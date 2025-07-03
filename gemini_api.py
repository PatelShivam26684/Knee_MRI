import os
import csv
import time
import concurrent.futures
import pandas as pd
from PIL import Image
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_random_exponential
from dotenv import load_dotenv

load_dotenv()

# === Configuration ===
API_KEY_1 = os.getenv("API_KEY_1")
API_KEY_2 = os.getenv("API_KEY_2")
API_KEY_3 = os.getenv("API_KEY_3")

# Gemini API keys for each prompt
API_KEYS = {
    'prompt1': API_KEY_1,
    'prompt2': API_KEY_2,
    'prompt3': API_KEY_3
}

# Base directory structure
BASE_DIR = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/volumetric_data'
GROUPS = {
    'Healthy': 'Healthy',
    'Partially_Injured': 'Partially Injured',
    'Completely_Ruptured': 'Completely Ruptured'
}

# CSV Output Path
OUTPUT_CSV = '/Users/shivampatel/Research/Knee MRI/14789903 (1)/final_acl_mri_classification.csv'

# Prompts
PROMPTS = {
    'prompt1': (
        "Here is a series of MRI images. Based on the imaging features of the anterior cruciate ligament (ACL), "
        "classify the condition into one of the following categories:\n"
        "A) Healthy\nB) Partially injured\nC) Completely ruptured\n"
        "Only return the letter; for example if you believe the classification is Healthy, then your response should be 'A'"
    ),
    'prompt2': (
        "You are given a 12-bit grayscale knee MRI volume extracted using a proton density weighted fat suppression technique. "
        "Based on the imaging features of the anterior cruciate ligament (ACL), classify the condition into one of the following categories:\n"
        "A) Healthy\nB) Partially injured\nC) Completely ruptured\n"
        "Only return the letter; for example if you believe the classification is Healthy, then your response should be 'A'"
    ),
    'prompt3': (
        "You are given a 12-bit grayscale knee MRI volume extracted using a proton density weighted fat suppression technique. "
        "A rectangular region of interest (ROI) has been manually selected from either the left or right knee. "
        "Based on the imaging features of the anterior cruciate ligament (ACL), classify the condition into one of the following categories:\n"
        "A) Healthy\nB) Partially injured\nC) Completely ruptured\n"
        "Please base your classification on signal intensity, continuity of the ligament, and any signs of disruption or abnormal morphology.\n"
        "Only return the letter; for example if you believe the classification is Healthy, then your response should be 'A'"
    )
}

# === Utility Functions ===

def get_images(folder):
    images = []
    for root, _, files in os.walk(folder):
        for file in sorted(files):
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                images.append(os.path.join(root, file))
    return images


@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(5))
def call_gemini(prompt_key, prompt_text, image_paths):
    genai.configure(api_key=API_KEYS[prompt_key])
    model = genai.GenerativeModel("gemini-2.5-pro-preview-06-05")
    images = [Image.open(img_path) for img_path in image_paths]
    result = model.generate_content([prompt_text] + images)
    return result.text.strip()


def get_label_from_group(group_folder_name):
    return GROUPS.get(group_folder_name, 'Unknown')

# === Main Processing Function ===

def process_study(group_name, exam_id, series_stem):
    true_label = get_label_from_group(group_name)
    exam_dir = os.path.join(BASE_DIR, group_name, exam_id)
    no_roi_dir = os.path.join(exam_dir, f"{series_stem}_png_images")
    roi_dir = os.path.join(exam_dir, f"{series_stem}_png_images_ROI")

    if not os.path.exists(no_roi_dir) or not os.path.exists(roi_dir):
        print(f"❌ Missing expected folders for {series_stem} in: {exam_dir}")
        return None

    no_roi_images = get_images(no_roi_dir)
    roi_images = get_images(roi_dir)

    if not no_roi_images or not roi_images:
        print(f"❌ No images found for {series_stem} in: {exam_dir}")
        return None

    # Run prompts in parallel
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        future_to_prompt = {
            executor.submit(call_gemini, 'prompt1', PROMPTS['prompt1'], no_roi_images): 'prompt1',
            executor.submit(call_gemini, 'prompt2', PROMPTS['prompt2'], no_roi_images): 'prompt2',
            executor.submit(call_gemini, 'prompt3', PROMPTS['prompt3'], roi_images): 'prompt3'
        }

        results = {'series': series_stem, 'label': true_label}
        for future in concurrent.futures.as_completed(future_to_prompt):
            prompt_key = future_to_prompt[future]
            try:
                results[prompt_key] = future.result()
            except Exception as e:
                results[prompt_key] = f"Error: {str(e)}"
                print(f"⚠️ Error in {prompt_key} for {series_stem}: {e}")

    return results


# === Resume Tracking and CSV Setup ===

if os.path.exists(OUTPUT_CSV):
    existing_df = pd.read_csv(OUTPUT_CSV)
    completed_series = set(existing_df['series'].tolist())
else:
    with open(OUTPUT_CSV, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['series', 'label', 'prompt1', 'prompt2', 'prompt3'])
    completed_series = set()

# === Walk Directory and Process Each .pck ===

for group_name in GROUPS.keys():
    group_dir = os.path.join(BASE_DIR, group_name)
    if not os.path.exists(group_dir):
        continue

    for exam_id in os.listdir(group_dir):
        exam_path = os.path.join(group_dir, exam_id)
        if not os.path.isdir(exam_path):
            continue

        for file in os.listdir(exam_path):
            if file.endswith('.pck'):
                series_stem = os.path.splitext(file)[0]  # e.g., "457491-6"
                if series_stem in completed_series:
                    continue

                print(f"🧪 Processing {group_name}/{exam_id}/{series_stem}...")
                row = process_study(group_name, exam_id, series_stem)
                if row:
                    with open(OUTPUT_CSV, 'a', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        writer.writerow([row['series'], row['label'], row['prompt1'], row['prompt2'], row['prompt3']])

                        # ✅ Print results to terminal
                        print("📊 Classification Result:")
                        print(f"Series     : {row['series']}")
                        print(f"True Label : {row['label']}")
                        print(f"Prompt 1   : {row['prompt1']}")
                        print(f"Prompt 2   : {row['prompt2']}")
                        print(f"Prompt 3   : {row['prompt3']}")
                        print("-" * 50)
