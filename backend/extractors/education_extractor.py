import re
from typing import List, Dict, Optional, Tuple
from models.resume import EducationItem

def extract_education(text: str) -> List[EducationItem]:
    """Extract education details with improved pattern matching"""
    education = []
    
    # Clean text - remove PDF artifacts
    cleaned_text = re.sub(r'\(cid:\d+\)', '', text)
    
    # More comprehensive education level keywords
    education_levels = {
        '10th': ['10th', 'ssc', 'matric', 'secondary', 'high school', 'class x'],
        '12th': ['12th', 'hsc', 'higher secondary', 'intermediate', 'puc', '+2', 'class xii', 'm\.p\.c', 'bipc'],
        'UG': ['bachelor', 'b\.?tech', 'b\.?e', 'b\.?sc', 'b\.?com', 'b\.?a', 'undergraduate', 'bsc', 'bca', 'bba', 'b\.?arch'],
        'PG': ['master', 'm\.?tech', 'm\.?e', 'm\.?sc', 'm\.?com', 'm\.?a', 'postgraduate', 'msc', 'mca', 'mba'],
        'Masters': ['masters', 'ms', 'm\.?s', 'm\.?tech'],
        'PhD': ['phd', 'doctorate', 'ph\.?d', 'doctoral']
    }
    
    # Domain patterns - expanded list
    domains = [
        'computer science', 'computer', 'cs', 'it', 'information technology',
        'engineering', 'mechanical', 'civil', 'electrical', 'electronics', 'ece', 'eee',
        'mathematics', 'physics', 'chemistry', 'biology', 'biotech',
        'commerce', 'business', 'management', 'economics',
        'arts', 'humanities', 'social science',
        'medical', 'pharmacy', 'nursing',
        'law', 'education'
    ]
    
    # Split text into lines
    lines = [line.strip() for line in cleaned_text.split('\n') if line.strip()]
    
    # Look for education section
    education_start = -1
    for i, line in enumerate(lines):
        if re.search(r'\b(education|qualification|academic background|academics)\b', line.lower()):
            education_start = i
            break
    
    # If education section found, process from there
    if education_start != -1:
        # Take next 15 lines or until next major section
        education_lines = []
        for i in range(education_start + 1, min(education_start + 15, len(lines))):
            # Stop if we hit another major section
            if re.search(r'\b(experience|work|skill|project|publication|achievement)\b', lines[i].lower()):
                break
            education_lines.append(lines[i])
    else:
        # Fallback: take all lines
        education_lines = lines
    
    # Process education entries
    i = 0
    while i < len(education_lines):
        line = education_lines[i].lower()
        
        # Check for education level
        detected_level = None
        detected_domain = None
        detected_year = None
        
        # Check each education level
        for level, keywords in education_levels.items():
            for keyword in keywords:
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, line):
                    detected_level = level
                    
                    # Extract domain from the same line
                    for domain in domains:
                        if domain in line:
                            detected_domain = domain
                            break
                    
                    # If domain not found, check common abbreviations
                    if not detected_domain:
                        if 'cs' in line or 'computer' in line:
                            detected_domain = 'computer science'
                        elif 'bsc' in line:
                            detected_domain = 'science'
                        elif 'bca' in line:
                            detected_domain = 'computer applications'
                        elif 'bba' in line:
                            detected_domain = 'business administration'
                        elif 'mpc' in line or 'm.p.c' in line:
                            detected_domain = 'mathematics physics chemistry'
                    
                    # Look for year in current or next line
                    year_match = re.search(r'(19|20)\d{2}', education_lines[i])
                    if year_match:
                        detected_year = year_match.group(0)
                    elif i + 1 < len(education_lines):
                        # Check next line for year
                        next_year_match = re.search(r'(19|20)\d{2}', education_lines[i + 1])
                        if next_year_match:
                            detected_year = next_year_match.group(0)
                            i += 1  # Skip next line since we used it
                    
                    # Extract institution (usually the text before parentheses)
                    institution_match = re.search(r'^(.*?)(?:\(|$)', education_lines[i])
                    institution = institution_match.group(1).strip() if institution_match else None
                    
                    education.append(EducationItem(
                        level=level,
                        domain=detected_domain,
                        institution=institution,
                        year=detected_year
                    ))
                    
                    # Move to next line after processing this entry
                    i += 1
                    break
            
            if detected_level:
                break
        
        # If no level detected, check if line contains an institution name
        # (Universities, Colleges, Schools often indicate education)
        if not detected_level and i < len(education_lines):
            line_text = education_lines[i]
            # Check for common institution indicators
            if any(indicator in line_text.lower() for indicator in 
                  ['university', 'college', 'school', 'institute', 'academy']):
                
                # Try to infer level from context
                inferred_level = None
                if 'university' in line_text.lower():
                    inferred_level = 'UG'  # Usually undergraduate
                elif 'college' in line_text.lower() and 'junior' in line_text.lower():
                    inferred_level = '12th'
                elif 'high school' in line_text.lower() or 'school' in line_text.lower():
                    inferred_level = '10th'
                
                if inferred_level:
                    # Look for domain in parentheses
                    domain_match = re.search(r'\((.*?)\)', line_text)
                    detected_domain = domain_match.group(1).strip() if domain_match else None
                    
                    # Look for year in next line
                    detected_year = None
                    if i + 1 < len(education_lines):
                        year_match = re.search(r'(19|20)\d{2}', education_lines[i + 1])
                        if year_match:
                            detected_year = year_match.group(0)
                            i += 1
                    
                    education.append(EducationItem(
                        level=inferred_level,
                        domain=detected_domain,
                        institution=line_text,
                        year=detected_year
                    ))
        
        i += 1
    
    # If still no education found, try a more aggressive search
    if not education:
        for line in lines:
            # Look for year patterns that might indicate education timeline
            year_match = re.search(r'(19|20)\d{2}.*?(?:-|–|to).*?(19|20)\d{2}', line)
            if year_match:
                # Check if line or previous line has education keywords
                line_index = lines.index(line)
                if line_index > 0:
                    prev_line = lines[line_index - 1].lower()
                    
                    # Determine level based on institution name
                    level = None
                    if any(word in prev_line for word in ['university', 'degree']):
                        level = 'UG'
                    elif any(word in prev_line for word in ['college', 'intermediate', 'puc']):
                        level = '12th'
                    elif any(word in prev_line for word in ['school', 'high school']):
                        level = '10th'
                    
                    if level:
                        education.append(EducationItem(
                            level=level,
                            domain=None,
                            institution=lines[line_index - 1] if line_index > 0 else None,
                            year=year_match.group(0).split('–')[0].strip() if '–' in year_match.group(0) else year_match.group(1)
                        ))
    
    return education