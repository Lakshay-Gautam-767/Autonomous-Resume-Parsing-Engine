import os
import json
import pandas as pd
import pdfplumber
import gdown  # New library for direct Drive download
from nlp_extractor import extract_information

# --- Directory Paths Setup ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PDF_FOLDER = os.path.join(DATA_DIR, "incoming_pdfs")
LOG_FILE = os.path.join(DATA_DIR, "processed_log.json")
CSV_FILE = os.path.join(DATA_DIR, "extracted_data.csv")

# ---> YAHAN APNA GOOGLE DRIVE FOLDER LINK DAALEIN <---
DRIVE_FOLDER_URL = "https://drive.google.com/drive/folders/17vVVEvx7fc0YeTXfiUXUEUJe6vZDrSxY?usp=sharing"

# Ensure directories exist
os.makedirs(PDF_FOLDER, exist_ok=True)

def sync_google_drive():
    """Downloads files directly from the provided Google Drive Link."""
    print("[*] Connecting to Google Drive...")
    try:
        # Downloads folder contents into PDF_FOLDER. Skips downloading if file already exists.
        gdown.download_folder(url=DRIVE_FOLDER_URL, output=PDF_FOLDER, quiet=True)
    except Exception as e:
        print(f"[!] Warning: Could not sync with Google Drive. Check link or internet. Error: {e}")

def extract_text_from_pdf(pdf_path):
    """Reads PDF and converts all pages into raw text."""
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    return text

def load_processed_log():
    """Loads the list of already processed PDFs (Skip Logic Engine)."""
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as file:
            return json.load(file)
    return []

def save_processed_log(log_list):
    """Saves the updated list of processed PDFs."""
    with open(LOG_FILE, "w") as file:
        json.dump(log_list, file, indent=4)

def append_to_csv(data_dict):
    """Appends newly extracted data directly to the CSV without overwriting."""
    df = pd.DataFrame([data_dict])
    if os.path.exists(CSV_FILE):
        df.to_csv(CSV_FILE, mode='a', header=False, index=False)
    else:
        df.to_csv(CSV_FILE, mode='w', header=True, index=False)

def process_new_resumes():
    """Main pipeline to download, scan, skip old files, and process new ones."""
    
    # 1. First, pull new files from Google Drive
    # sync_google_drive()
    
    processed_files = load_processed_log()
    new_files_found = False

    # 2. Scan the local folder
    for filename in os.listdir(PDF_FOLDER):
        if filename.endswith(".pdf"):
            # --- THE SKIP LOGIC ---
            if filename in processed_files:
                continue # Skip processing if already in log
            
            print(f"[*] New Resume Detected: Processing {filename}...")
            new_files_found = True
            file_path = os.path.join(PDF_FOLDER, filename)
            
            # 3. Read Text
            raw_text = extract_text_from_pdf(file_path)
            
            # 4. Extract Data using our Brain
            structured_data = extract_information(raw_text)
            
            # 5. Append to CSV
            append_to_csv(structured_data)
            
            # 6. Mark as processed
            processed_files.append(filename)
            save_processed_log(processed_files)
            print(f"[+] Successfully appended {filename} data to CSV.\n")

    if not new_files_found:
        pass # Silently wait if no new files are found