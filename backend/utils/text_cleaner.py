import re
from typing import Dict  # Add this import

def clean_text(text: str) -> str:
    """Clean and normalize text for parsing"""
    text = text.replace('\n', ' ')
    text = re.sub(r'\s+', ' ', text)
    text = text.lower()
    return text.strip()

def extract_sections(text: str) -> Dict[str, str]:
    """Attempt to identify sections in resume"""
    sections = {}
    # Common section headers
    patterns = {
        'personal': r'(personal\s+(details|information)|contact|about)',
        'education': r'(education|qualification|academic)',
        'experience': r'(experience|work\s+history|employment)',
        'publications': r'(publications|papers|research)'
    }
    
    lines = text.split('\n')
    current_section = 'other'
    
    for line in lines:
        line_lower = line.lower().strip()
        for section, pattern in patterns.items():
            if re.search(pattern, line_lower):
                current_section = section
                sections[current_section] = ''
                break
        
        if current_section in sections:
            sections[current_section] += line + '\n'
        else:
            sections[current_section] = line + '\n'
    
    return sections