import re
from models.resume import Publications

def extract_publications(text: str) -> Publications:
    """Extract count of books, conferences, workshops"""
    text_lower = text.lower()
    
    # Count books
    book_keywords = ['book', 'textbook', 'monograph', 'publication']
    books = 0
    for keyword in book_keywords:
        books += len(re.findall(r'\b' + keyword + r'\b', text_lower))
    
    # Count conferences
    conf_keywords = [
        'conference', 'conf\.', 'symposium', 'proceedings',
        'international.*conference', 'national.*conference'
    ]
    conferences = 0
    for keyword in conf_keywords:
        conferences += len(re.findall(keyword, text_lower))
    
    # Count workshops
    workshop_keywords = ['workshop', 'seminar', 'webinar', 'training']
    workshops = 0
    for keyword in workshop_keywords:
        workshops += len(re.findall(r'\b' + keyword + r'\b', text_lower))
    
    # Remove duplicates by looking for numbered lists
    lines = text.split('\n')
    for line in lines:
        if re.search(r'^\d+\.', line.strip()):
            if any(keyword in line.lower() for keyword in book_keywords):
                books = max(books, 1)
            if any(keyword in line.lower() for keyword in conf_keywords):
                conferences = max(conferences, 1)
            if any(keyword in line.lower() for keyword in workshop_keywords):
                workshops = max(workshops, 1)
    
    return Publications(
        books=min(books, 10),  # Cap at reasonable number
        conferences=min(conferences, 20),
        workshops=min(workshops, 15)
    )