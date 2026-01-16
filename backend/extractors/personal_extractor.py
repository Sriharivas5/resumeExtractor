# import re
# import spacy
# from typing import Dict

# # Load spaCy model
# try:
#     nlp = spacy.load("en_core_web_sm")
# except:
#     # Create a minimal nlp object if model not available
#     class SimpleNLP:
#         def __init__(self, text):
#             self.text = text
#         @property
#         def ents(self):
#             return []
#     nlp = type('MockNLP', (), {'__call__': lambda self, text: SimpleNLP(text)})()

# def extract_personal_info(text: str) -> Dict[str, str]:
#     """Extract name, email, and mobile number"""
#     info = {
#         "name": "",
#         "email": "",
#         "mobile": ""
#     }
    
#     # Clean text - remove PDF artifacts and normalize spaces
#     cleaned_text = re.sub(r'\(cid:\d+\)', '', text)  # Remove (cid:xxx)
#     cleaned_text = re.sub(r'\s+', ' ', cleaned_text)  # Normalize multiple spaces to single
    
#     # Extract email
#     email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
#     emails = re.findall(email_pattern, text)
#     if emails:
#         info["email"] = emails[0]
    
#     # Extract mobile numbers - Handle various formats including spaces
#     mobile_patterns = [
#         # Indian numbers with country code
#         r'(\+91[\-\s]?)?[789]\d{2}[\s\-]?\d{3}[\s\-]?\d{4}',
#         # 10 digit numbers with possible spaces/dashes: XXX XX XXXXX or XXXXX XXXXX
#         r'(?<!\d)([789]\d{2})[\s\-]?(\d{3})[\s\-]?(\d{4})(?!\d)',
#         # Generic 10 digit (with spaces/dashes in middle)
#         r'(?<!\d)(\d{3,5})[\s\-\.]?(\d{3,5})[\s\-\.]?(\d{3,4})(?!\d)',
#         # Simple 10 consecutive digits
#         r'(?<!\d)\d{10}(?!\d)',
#         # For your specific case: 5 digits, space, 5 digits
#         r'(?<!\d)(\d{5})\s(\d{5})(?!\d)',
#     ]
    
#     # Also look for phone/mobile keywords
#     phone_keywords = ['phone', 'mobile', 'contact', 'tel', 'ph:', 'mob:']
    
#     # Search line by line (phone numbers often appear on their own line)
#     lines = text.split('\n')
#     for line in lines:
#         line_clean = re.sub(r'\(cid:\d+\)', '', line)
#         line_clean = re.sub(r'\s+', ' ', line_clean).strip()
        
#         # Check if line contains phone keywords
#         has_phone_keyword = any(keyword in line_clean.lower() for keyword in phone_keywords)
        
#         for pattern in mobile_patterns:
#             matches = re.findall(pattern, line_clean)
#             if matches:
#                 # Flatten the match and join if it's a tuple
#                 if isinstance(matches[0], tuple):
#                     phone_num = ''.join(matches[0])
#                 else:
#                     phone_num = str(matches[0])
                
#                 # Clean the number (remove spaces, dashes, dots)
#                 phone_num = re.sub(r'[\s\-\.]', '', phone_num)
                
#                 # Validate it's 10 digits and starts with 7,8,9 for India
#                 if len(phone_num) == 10 and phone_num[0] in '789':
#                     info["mobile"] = phone_num
#                     break
        
#         if info["mobile"]:
#             break
    
#     # If still not found, search in entire cleaned text
#     if not info["mobile"]:
#         for pattern in mobile_patterns:
#             matches = re.findall(pattern, cleaned_text)
#             if matches:
#                 if isinstance(matches[0], tuple):
#                     phone_num = ''.join(matches[0])
#                 else:
#                     phone_num = str(matches[0])
                
#                 phone_num = re.sub(r'[\s\-\.]', '', phone_num)
                
#                 if len(phone_num) == 10 and phone_num[0] in '789':
#                     info["mobile"] = phone_num
#                     break
    
#     # Extract name - improved logic
#     lines = text.split('\n')
    
#     # Method 1: Look for name in first few non-empty lines
#     for line in lines[:5]:
#         line = line.strip()
#         if line and not any(keyword in line.lower() for keyword in 
#                            ['email', 'phone', 'mobile', 'contact', '@', 'linkedin', 'github', 'http']):
#             # Check if line looks like a name (not too long, no special chars)
#             if 2 <= len(line.split()) <= 4 and not re.search(r'[\d@#&]', line):
#                 info["name"] = line
#                 break
    
#     # Method 2: Use spaCy if available and name not found
#     if not info["name"] and hasattr(nlp, '__call__'):
#         for line in lines[:5]:
#             doc = nlp(line.strip())
#             for ent in doc.ents:
#                 if ent.label_ == "PERSON":
#                     info["name"] = ent.text
#                     break
#             if info["name"]:
#                 break
    
#     # Method 3: If name contains email/mobile, clean it
#     if info["name"]:
#         # Remove any numbers or email-like patterns from name
#         info["name"] = re.sub(r'\d+', '', info["name"]).strip()
#         info["name"] = re.sub(r'@.+', '', info["name"]).strip()
    
#     return info

import re
import spacy
from typing import Dict

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except:
    nlp = None

def extract_personal_info(text: str) -> Dict[str, str]:
    """Extract name, email, and mobile number"""
    info = {
        "name": "",
        "email": "",
        "mobile": ""
    }
    
    # Clean text - remove PDF artifacts and normalize spaces
    cleaned_text = re.sub(r'\(cid:\d+\)', '', text)
    cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
    
    # Extract email
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_pattern, text)
    if emails:
        info["email"] = emails[0]
    
    # Extract mobile numbers
    cleaned_text_for_phone = re.sub(r'\(cid:\d+\)', '', text)
    mobile_patterns = [
        r'(\+91[\-\s]?)?[789]\d{2}[\s\-]?\d{3}[\s\-]?\d{4}',
        r'(?<!\d)([789]\d{2})[\s\-]?(\d{3})[\s\-]?(\d{4})(?!\d)',
        r'(?<!\d)(\d{5})\s(\d{5})(?!\d)',
        r'(?<!\d)\d{10}(?!\d)',
    ]
    
    for pattern in mobile_patterns:
        matches = re.findall(pattern, cleaned_text_for_phone)
        if matches:
            if isinstance(matches[0], tuple):
                phone_num = ''.join(matches[0])
            else:
                phone_num = str(matches[0])
            
            phone_num = re.sub(r'[\s\-\.]', '', phone_num)
            
            if len(phone_num) == 10 and phone_num[0] in '789':
                info["mobile"] = phone_num
                break
    
    # SIMPLE NAME EXTRACTION - Just take the first non-empty line
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    if lines:
        # Skip lines that contain email, phone, or URLs
        for line in lines[:5]:  # Check first 5 lines
            line_lower = line.lower()
            if (not any(keyword in line_lower for keyword in 
                       ['email', 'phone', 'mobile', '@', 'http', 'linkedin', 'github', 'summary']) and
                len(line) > 2 and len(line) < 50 and  # Reasonable name length
                not re.search(r'\d', line)):  # No numbers in name
                info["name"] = line
                break
        
        # If still not found, take first line that doesn't look like contact info
        if not info["name"]:
            for line in lines[:3]:
                if not re.search(r'[@\d]', line) and 2 <= len(line) <= 40:
                    info["name"] = line
                    break
    
    return info