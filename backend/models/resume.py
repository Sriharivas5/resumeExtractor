# # models/resume.py
# from pydantic import BaseModel, EmailStr
# from typing import List, Optional, Dict, Union

# class EducationItem(BaseModel):
#     level: str
#     domain: Optional[str] = None
#     institution: Optional[str] = None
#     year: Optional[str] = None

# class Experience(BaseModel):
#     type: str
#     total_years: Optional[float] = None
#     details: Optional[List[str]] = None



# class Publications(BaseModel):
#     books: int = 0
#     conferences: int = 0
#     workshops: int = 0

# class ResumeData(BaseModel):
#     personal: Dict[str, str]
#     education: List[EducationItem]
#     experience: Experience
#     publications: Publications
#     raw_text: Optional[str] = None


from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Union

class EducationItem(BaseModel):
    level: str  # "10th", "12th", "UG", "PG", "PhD", "Masters"
    domain: Optional[str] = None
    institution: Optional[str] = None
    year: Optional[str] = None

class Experience(BaseModel):
    type: str  # "teaching" or "non-teaching"
    total_years: Optional[float] = None
    details: Optional[List[str]] = None  # Detailed experience entries
    job_roles: Optional[List[str]] = None  # Clean job titles
    summary_experience: Optional[float] = None  # From summary section
    calculated_experience: Optional[float] = None  # From date calculation

class Publications(BaseModel):
    books: int = 0
    conferences: int = 0
    workshops: int = 0

class ResumeData(BaseModel):
    personal: Dict[str, str]
    education: List[EducationItem]
    experience: Experience
    publications: Publications
    raw_text: Optional[str] = None