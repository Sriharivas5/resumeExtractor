import re
from typing import Dict, Optional, List, Tuple
from models.resume import Experience

def extract_experience(text: str) -> Experience:
    """Extract teaching/non-teaching experience with improved logic"""
    
    # Clean text
    cleaned_text = re.sub(r'\(cid:\d+\)', '', text)
    text_lower = cleaned_text.lower()
    
    # Expanded keyword lists with weights
    teaching_keywords = {
        'teacher': 2, 'lecturer': 3, 'professor': 3, 'faculty': 2, 'instructor': 2,
        'teaching': 3, 'academic': 2, 'education': 1, 'university': 1, 'college': 1,
        'school': 1, 'mentor': 1, 'tutor': 1, 'trainer': 1
    }
    
    non_teaching_keywords = {
        'developer': 3, 'engineer': 3, 'programmer': 2, 'software': 2, 'web': 2,
        'frontend': 3, 'backend': 3, 'full stack': 3, 'full-stack': 3,
        'manager': 2, 'analyst': 2, 'consultant': 2, 'architect': 2,
        'industry': 1, 'corporate': 1, 'business': 1, 'company': 1,
        'intern': 1, 'internship': 1, 'fresher': 1, 'entry level': 1
    }
    
    # Calculate scores for teaching vs non-teaching
    teaching_score = 0
    non_teaching_score = 0
    
    for word, weight in teaching_keywords.items():
        if word in text_lower:
            teaching_score += weight
    
    for word, weight in non_teaching_keywords.items():
        if word in text_lower:
            non_teaching_score += weight
    
    # Determine type
    exp_type = "non-teaching" if non_teaching_score > teaching_score else "teaching"
    
    # Extract total years of experience - Improved patterns
    total_years = None
    
    # Pattern 1: Look for experience summary at the beginning
    summary_patterns = [
        r'(\d+\.?\d*)\+?\s*years?\s*(?:of|experience|exp\.?)',  # "1.8+ years of experience"
        r'experience\s*[:\-]?\s*(\d+\.?\d*)\+?\s*years?',  # "Experience: 1.8+ years"
        r'(\d+\.?\d*)\s*yrs?',  # "1.8 yrs"
        r'(\d+)\+?\s*years?',  # "2 years"
    ]
    
    # Check first 10 lines for experience summary
    lines = cleaned_text.split('\n')[:10]
    for line in lines:
        line_lower = line.lower()
        
        # Skip lines that are clearly not experience summary
        if any(word in line_lower for word in ['email', 'phone', 'linkedin', 'github', 'http']):
            continue
            
        for pattern in summary_patterns:
            matches = re.findall(pattern, line_lower)
            if matches:
                try:
                    # Take the first match
                    years = float(matches[0])
                    
                    # Validate it's a reasonable number (0-40 years)
                    if 0 <= years <= 40:
                        total_years = years
                        break
                except ValueError:
                    continue
        if total_years:
            break
    
    # Pattern 2: Look for decimal numbers with "years" in the text
    if total_years is None:
        decimal_patterns = [
            r'(\d+\.\d+)\+?\s*years?',  # "1.8+ years"
            r'(\d+\.\d+)\s*yrs?',  # "1.8 yrs"
        ]
        
        for pattern in decimal_patterns:
            matches = re.findall(pattern, text_lower)
            if matches:
                try:
                    # Take the smallest reasonable number (often the total experience)
                    valid_years = [float(m) for m in matches if 0 <= float(m) <= 40]
                    if valid_years:
                        total_years = min(valid_years)
                        break
                except ValueError:
                    continue
    
    # Pattern 3: Look for experience in dates (difference between years)
    if total_years is None:
        # Find all years in the text
        year_matches = re.findall(r'(19|20)\d{2}', cleaned_text)
        if year_matches:
            years = [int(y) for y in year_matches]
            if len(years) >= 2:
                # Calculate max range between years (could indicate total experience)
                min_year = min(years)
                max_year = max(years)
                year_diff = max_year - min_year
                
                # If difference is reasonable (1-40 years), use it
                if 1 <= year_diff <= 40:
                    total_years = float(year_diff)
    
    # Extract experience details
    experience_details = []
    
    # Look for experience section
    exp_section_found = False
    lines = cleaned_text.split('\n')
    
    for i, line in enumerate(lines):
        line_lower = line.lower().strip()
        
        # Find experience section
        if not exp_section_found and re.search(r'\b(experience|work history|employment|professional experience)\b', line_lower):
            exp_section_found = True
            continue
        
        # Collect lines in experience section
        if exp_section_found and i + 1 < len(lines):
            # Stop if we hit another major section
            next_line_lower = lines[i + 1].lower() if i + 1 < len(lines) else ""
            if re.search(r'\b(education|skill|project|publication|achievement|certification)\b', next_line_lower):
                break
            
            # Skip empty lines and lines that are clearly not job entries
            if line.strip() and len(line.strip()) > 10:
                # Look for job title patterns
                if any(indicator in line_lower for indicator in 
                      ['developer', 'engineer', 'manager', 'analyst', 'consultant',
                       'intern', 'associate', 'specialist', 'lead', 'senior', 'junior']):
                    experience_details.append(line.strip())
    
    # If no details found in section, look for bullet points with dates
    if not experience_details:
        for i, line in enumerate(lines):
            # Look for bullet points or job entries
            if re.search(r'^[•\-–*]\s+', line) or re.search(r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{4}', line.lower()):
                if len(line.strip()) > 20:  # Reasonable length for a job entry
                    experience_details.append(line.strip())
    
    # Clean up details
    if experience_details:
        # Limit to top 5 most recent/relevant entries
        experience_details = experience_details[:5]
    
    return Experience(
        type=exp_type,
        total_years=total_years,
        details=experience_details if experience_details else None
    )

# Helper function to calculate experience from dates
def calculate_experience_from_dates(text: str) -> Optional[float]:
    """Calculate total experience by analyzing date ranges"""
    # Find date ranges like "Jan 2020 - Dec 2022" or "2020-2022"
    date_ranges = []
    
    # Pattern for month year ranges
    month_range_pattern = r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{4})\s*[–\-to]+\s*(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{4})'
    month_matches = re.findall(month_range_pattern, text.lower())
    
    for match in month_matches:
        try:
            start_year = int(match[1])
            end_year = int(match[3])
            if start_year <= end_year:
                # Approximate to years (could be more precise with months)
                years = end_year - start_year + 1  # +1 for inclusive
                date_ranges.append(years)
        except:
            continue
    
    # Pattern for year ranges
    year_range_pattern = r'(\d{4})\s*[–\-to]+\s*(\d{4})'
    year_matches = re.findall(year_range_pattern, text)
    
    for match in year_matches:
        try:
            start_year = int(match[0])
            end_year = int(match[1])
            if start_year <= end_year:
                years = end_year - start_year + 1  # +1 for inclusive
                date_ranges.append(years)
        except:
            continue
    
    # Sum up all date ranges
    if date_ranges:
        total = sum(date_ranges)
        # Cap at reasonable maximum
        return min(float(total), 40.0)
    
    return None