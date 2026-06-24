import spacy
import re

# Initialize the NLP Model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("System Alert: NLP model not found. Run 'python -m spacy download en_core_web_sm' in terminal.")

def extract_information(text):
    """
    Upgraded NLP Extractor for high accuracy on real-world unstructured PDFs.
    """
    data = {
        "Name": "N/A",
        "Email ID": "N/A",
        "Contact Number": "N/A",
        "Designation": "N/A",
        "Experience": "N/A",
        "Skills": "N/A",
        "Projects": "N/A"
    }
    
    # Basic text cleanup to remove extra spaces and newlines for better regex matching
    text_clean = re.sub(r'\s+', ' ', text)
    
    # --- 1. RegEx Operations (High Precision) ---
    
    # Email Extraction
    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    if email_match:
        data["Email ID"] = email_match.group()
        
    # Phone Number Extraction (Fixed Excel E+11 notation issue)
    phone_match = re.search(r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b', text)
    if phone_match:
        # Prepend apostrophe so Excel reads it as text, not a scientific number
        data["Contact Number"] = f"'{phone_match.group()}" 
        
    # Experience Extraction (Scans all years mentioned and extracts the logical max)
    exp_matches = re.findall(r'(\d+)\+?\s*(?:years?|yrs?)', text_clean, re.IGNORECASE)
    if exp_matches:
        try:
            # Convert to int, filter out absurd numbers (like 100 years), and take the max
            years = max([int(e) for e in exp_matches if int(e) < 40])
            data["Experience"] = f"{years} Years"
        except ValueError:
            pass
            
    # Project Extraction (Fallback to URLs/GitHub links if standard keywords fail)
    project_keywords = re.findall(r'(?:Project|Title|Built):\s*([A-Z][a-zA-Z0-9\s]+)', text)
    project_links = re.findall(r'(github\.com/[^\s]+)', text_clean, re.IGNORECASE)
    
    if project_keywords:
        data["Projects"] = " | ".join([p.strip() for p in project_keywords[:3]])
    elif project_links:
        data["Projects"] = " | ".join(set(project_links[:3])) # Takes top 3 unique repo links
        
    # --- 2. NER & Keyword Operations (Contextual) ---
    
    # Name Extraction (NER) - OPTIMIZED: Only scan the first 300 characters to avoid catching random words
    doc_start = nlp(text[:300])
    for ent in doc_start.ents:
        if ent.label_ == "PERSON" and "github" not in ent.text.lower() and "java" not in ent.text.lower():
            # Ensure the name is realistically short (1 to 3 words)
            if 0 < len(ent.text.split()) <= 3:
                data["Name"] = ent.text.replace('\n', ' ').strip()
                break 
                
    # Designation Extraction (Expanded List)
    roles = ['data scientist', 'data analyst', 'machine learning engineer', 'ai engineer', 'software engineer', 'software developer', 'python developer', 'frontend developer', 'backend developer', 'full stack developer']
    for role in roles:
        if re.search(rf'\b{role}\b', text_clean, re.IGNORECASE):
            data["Designation"] = role.title()
            break
            
    # Skills Extraction
    skill_keywords = ['python', 'sql', 'machine learning', 'deep learning', 'nlp', 'power bi', 'tableau', 'aws', 'azure', 'c++', 'java', 'react', 'excel', 'pandas', 'numpy']
    found_skills = [skill.title() for skill in skill_keywords if re.search(rf'\b{skill}\b', text_clean, re.IGNORECASE)]
    if found_skills:
        data["Skills"] = ", ".join(found_skills)
        
    return data