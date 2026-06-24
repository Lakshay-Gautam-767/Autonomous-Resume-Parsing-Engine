import time
from file_manager import process_new_resumes

print("==================================================")
print("        AUTOMATED RESUME PARSER INITIALIZED       ")
print("==================================================")
print("Monitoring 'data/incoming_pdfs' folder for new files...")
print("Press Ctrl+C to terminate the system.\n")

try:
    # Endless loop to keep the system "LIVE" as requested
    while True:
        process_new_resumes()
        time.sleep(5)  # Scans the folder every 5 seconds
        
except KeyboardInterrupt:
    print("\n[!] System shut down securely. All data saved.")