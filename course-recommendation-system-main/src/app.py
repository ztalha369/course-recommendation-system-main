# --------------------------
# File: app.py
# --------------------------

import streamlit as st
import pandas as pd
from pathlib import Path
import base64
import os
import re
from experta import *

# --------------------------
# PAGE CONFIG & LOGO HELPER
# --------------------------
st.set_page_config(
    page_title="SZABIST BS (AI) Course Registration Advisor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent.parent

def get_logo_base64():
    """Search common locations for szabist-logo.png and return base64 string"""
    possible_paths = [
        BASE_DIR / "assets" / "szabist-logo.png",
        BASE_DIR / "szabist-logo.png",
        BASE_DIR / "data" / "szabist-logo.png",
        BASE_DIR / "src" / "szabist-logo.png",
    ]
    for path in possible_paths:
        if path.exists():
            with open(path, "rb") as img_file:
                return base64.b64encode(img_file.read()).decode("utf-8")
    return None

LOGO_B64 = get_logo_base64()

# --------------------------
# SZABIST CUSTOM THEME CSS
# --------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    /* Remove Streamlit Default Dark Top Header & Decoration Bar */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 2.5rem !important;
    }
    div[data-testid="stDecoration"],
    div[data-testid="stToolbar"] {
        display: none !important;
    }

    /* Global App Background & Typography */
    .stApp {
        background: linear-gradient(180deg, #EEF3F9 0%, #F7FAFC 100%);
        color: #1A202C;
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }

    .block-container {
        padding-top: 0.75rem !important;
        padding-bottom: 2.5rem;
        max-width: 1240px;
    }

    /* SZABIST Hero Banner with Logo Flex Layout */
    .szabist-banner {
        background: linear-gradient(125deg, #00152E 0%, #002855 55%, #004B87 100%);
        padding: 1.65rem 2rem;
        border-radius: 16px;
        border-bottom: 5px solid #D4AF37;
        box-shadow: 0 12px 28px rgba(0, 27, 58, 0.18);
        margin-bottom: 1.25rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.5rem;
        position: relative;
        overflow: hidden;
    }
    .szabist-banner-text {
        flex: 1;
        z-index: 1;
    }
    .szabist-logo-box {
        background: #FFFFFF;
        padding: 0.65rem 0.85rem;
        border-radius: 12px;
        border: 2px solid #D4AF37;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        z-index: 1;
    }
    .szabist-logo-box img {
        height: 82px;
        width: auto;
        display: block;
    }
    .szabist-badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-bottom: 0.65rem;
    }
    .szabist-uni-tag {
        display: inline-block;
        background-color: rgba(212, 175, 55, 0.18);
        color: #F7DC6F;
        border: 1px solid rgba(212, 175, 55, 0.75);
        padding: 0.22rem 0.75rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.7px;
        text-transform: uppercase;
    }
    .szabist-dept-tag {
        display: inline-block;
        background-color: rgba(255, 255, 255, 0.12);
        color: #E2E8F0;
        border: 1px solid rgba(255, 255, 255, 0.25);
        padding: 0.22rem 0.75rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
    }
    .szabist-banner h1 {
        color: #FFFFFF !important;
        font-size: 1.95rem !important;
        font-weight: 800 !important;
        margin: 0 0 0.35rem 0 !important;
        letter-spacing: -0.4px;
    }
    .szabist-banner p {
        color: #CBD5E1 !important;
        font-size: 0.94rem !important;
        margin: 0 !important;
    }

    /* Status & Policy Cards */
    .policy-bar {
        background: #FFFFFF;
        border-left: 5px solid #D4AF37;
        border-top: 1px solid #E2E8F0;
        border-right: 1px solid #E2E8F0;
        border-bottom: 1px solid #E2E8F0;
        padding: 0.9rem 1.25rem;
        border-radius: 10px;
        box-shadow: 0 4px 12px rgba(0, 33, 71, 0.05);
        margin-bottom: 1.25rem;
        font-size: 0.93rem;
        color: #002147;
        font-weight: 500;
    }

    /* Sidebar Styling (SZABIST Royal Navy) */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #001833 0%, #00264D 100%);
        border-right: 3px solid #D4AF37;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stCaption {
        color: #F8FAFC !important;
    }
    section[data-testid="stSidebar"] .stCheckbox label span {
        color: #F8FAFC !important;
    }
    .sidebar-logo-card {
        background: #FFFFFF;
        border-radius: 10px;
        padding: 0.55rem 0.75rem;
        border: 2px solid #D4AF37;
        text-align: center;
        margin-bottom: 0.85rem;
    }
    .sidebar-logo-card img {
        max-height: 62px;
        width: auto;
    }

    /* Sidebar Gold Action Buttons */
    section[data-testid="stSidebar"] div.stButton > button {
        background: linear-gradient(90deg, #D4AF37 0%, #E5C158 100%);
        color: #001833 !important;
        border: none;
        border-radius: 8px;
        font-weight: 700;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    section[data-testid="stSidebar"] div.stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 14px rgba(212, 175, 55, 0.35);
    }

    /* Metric KPI Cards */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #003366;
        border-radius: 12px;
        padding: 1.05rem 1.2rem;
        box-shadow: 0 6px 16px rgba(0, 33, 71, 0.06);
        transition: transform 0.15s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-top-color: #D4AF37;
    }
    div[data-testid="stMetric"] label {
        color: #475569 !important;
        font-weight: 600 !important;
        font-size: 0.82rem !important;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #002147 !important;
        font-weight: 800 !important;
        font-size: 1.65rem !important;
    }

    /* Fix Tab Labels Contrast (Active & Inactive) */
    div[data-baseweb="tab-list"] {
        background-color: transparent !important;
        border-bottom: 1px solid #CBD5E1 !important;
        gap: 0.5rem !important;
    }
    button[data-baseweb="tab"],
    button[data-baseweb="tab"] p,
    button[data-baseweb="tab"] span,
    button[data-baseweb="tab"] div {
        background-color: transparent !important;
        color: #1E293B !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        opacity: 1 !important;
        -webkit-text-fill-color: #1E293B !important;
    }
    button[data-baseweb="tab"][aria-selected="true"],
    button[data-baseweb="tab"][aria-selected="true"] p,
    button[data-baseweb="tab"][aria-selected="true"] span,
    button[data-baseweb="tab"][aria-selected="true"] div {
        color: #002147 !important;
        font-weight: 700 !important;
        -webkit-text-fill-color: #002147 !important;
    }
    div[data-baseweb="tab-highlight"] {
        background-color: #D4AF37 !important;
        height: 3px !important;
    }

    /* Fix Expander Header Bar & Text Contrast */
    div[data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 10px !important;
        margin-bottom: 0.65rem !important;
        box-shadow: 0 3px 8px rgba(0, 33, 71, 0.05) !important;
        overflow: hidden !important;
    }
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary:hover,
    div[data-testid="stExpander"] summary:focus,
    div[data-testid="stExpander"] details summary {
        background-color: #F8FAFC !important;
        background-image: none !important;
        color: #002147 !important;
        font-weight: 700 !important;
        opacity: 1 !important;
    }
    div[data-testid="stExpander"] summary * {
        color: #002147 !important;
        background: transparent !important;
        opacity: 1 !important;
    }
    div[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
        background-color: #FFFFFF !important;
        color: #1A202C !important;
    }

    /* Download Button */
    div.stDownloadButton > button {
        background: linear-gradient(90deg, #001B3A 0%, #003366 100%) !important;
        color: #FFFFFF !important;
        border: 2px solid #D4AF37 !important;
        border-radius: 10px;
        font-weight: 700;
        padding: 0.65rem 1.4rem;
        box-shadow: 0 6px 14px rgba(0, 33, 71, 0.15);
    }
    div.stDownloadButton > button:hover {
        background: #D4AF37 !important;
        color: #001B3A !important;
    }

    /* Empty State Welcome Box */
    .welcome-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #D4AF37;
        border-radius: 14px;
        padding: 1.75rem;
        box-shadow: 0 8px 20px rgba(0, 33, 71, 0.06);
        margin-top: 0.5rem;
    }
    .welcome-card h3 {
        color: #002147;
        margin-top: 0;
    }

    /* Footer */
    .szabist-footer {
        text-align: center;
        color: #475569;
        font-size: 0.85rem;
        padding: 1.2rem 0 0.5rem 0;
        border-top: 2px solid #DCE4EE;
        margin-top: 2.2rem;
    }
    .szabist-footer strong {
        color: #002147;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------
# EXPERT SYSTEM CLASSES
# --------------------------
class StudentInfo(Fact):
    """Fact to store student information"""
    pass

class Course(Fact):
    """Fact to store course information"""
    pass

class Recommendation(Fact):
    """Fact to store course recommendations"""
    pass

class Explanation(Fact):
    """Fact to store explanation for recommendations"""
    pass

class CourseRecommendationSystem(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.courses = []
        self.recommended_courses = []
        self.total_credits = 0
        self.max_credits = 0
        self.max_courses = 99
        self.academic_standing = ""
        self.student_data = {}
        self.skipped_courses = []
        self.explanations = []

    def load_courses_from_dataframe(self, df):
        """Load courses from pandas DataFrame"""
        self.courses = []
        for _, row in df.iterrows():
            course = {
                'code': str(row['Course Code']).strip() if pd.notna(row['Course Code']) else '',
                'name': str(row['Course Name']).strip() if pd.notna(row['Course Name']) else '',
                'description': str(row['Description']).strip() if pd.notna(row['Description']) else '',
                'prerequisites': self._parse_course_list(row['Prerequisites']),
                'corequisites': self._parse_course_list(row['Co-requisites']),
                'credit_hours': int(row['Credit Hours']) if pd.notna(row['Credit Hours']) else 0,
                'semester_offered': str(row['Semester Offered']).strip() if pd.notna(row['Semester Offered']) else '',
                'program_track': str(row['Program/Track']).strip() if pd.notna(row['Program/Track']) else ''
            }
            if course['code']:
                self.courses.append(course)

    def _parse_course_list(self, course_string):
        """Parse semicolon- or comma-separated course codes"""
        if pd.isna(course_string) or str(course_string).strip() == '' or str(course_string).strip().lower() in ['none', '-']:
            return []
        tokens = re.split(r'[;,|]', str(course_string))
        return [re.sub(r'\s+', ' ', code.strip()) for code in tokens if code.strip() and code.strip() != '-']

    def _is_track_eligible(self, program_track):
        """Check if course is eligible for BS (AI) program"""
        track_lower = str(program_track or '').strip().lower()
        if not track_lower or track_lower == 'nan':
            return True
        return any(key in track_lower for key in ['all', 'bs', 'ai', 'elective', 'core', 'computing'])

    def _is_semester_eligible(self, semester_offered, current_semester, session_type):
        """Check if course is offered in current semester or Summer remedial session"""
        if session_type == "Summer (Remedial)":
            return True
        offered_lower = semester_offered.strip().lower()
        current_lower = current_semester.strip().lower()
        if offered_lower in ['both', 'all', 'any']:
            return True
        if offered_lower == current_lower:
            return True
        if 'elective' in offered_lower and current_lower in ['semester 4', 'semester 5', 'semester 6', 'semester 7', 'semester 8']:
            return True
        return False

    def _has_prerequisites(self, prerequisites, passed_courses):
        """Check if student has completed all prerequisites"""
        passed_set = {re.sub(r'\s+', ' ', p.strip()) for p in passed_courses}
        return all(re.sub(r'\s+', ' ', prereq.strip()) in passed_set for prereq in prerequisites)

    def _has_corequisites(self, corequisites, passed_courses, current_recommendations):
        """Check if corequisites are satisfied (passed or being taken concurrently)"""
        passed_set = {re.sub(r'\s+', ' ', p.strip()) for p in passed_courses}
        rec_set = {re.sub(r'\s+', ' ', r.strip()) for r in current_recommendations}
        for coreq in corequisites:
            c_norm = re.sub(r'\s+', ' ', coreq.strip())
            if c_norm not in passed_set and c_norm not in rec_set:
                return False
        return True

    def _completed_credits(self, passed_courses):
        """Calculate total earned credit hours from passed courses"""
        passed_set = {re.sub(r'\s+', ' ', p.strip()) for p in passed_courses}
        return sum(c['credit_hours'] for c in self.courses if re.sub(r'\s+', ' ', c['code'].strip()) in passed_set)

    @Rule(StudentInfo(cgpa=MATCH.cgpa, session_type=MATCH.session_type, extra_course_approved=MATCH.extra_approved))
    def apply_szabist_handbook_policy(self, cgpa, session_type, extra_approved):
        """SZABIST Student Handbook 2026-27 Registration & Probation Policy"""
        if session_type == "Summer (Remedial)":
            self.max_credits = 8
            self.max_courses = 3
            self.academic_standing = "Summer Remedial Session (Max 3 Courses / 8 Cr Hrs; Non-Probation)"
        elif cgpa < 1.75:
            self.max_credits = 12
            self.max_courses = 4  # N - 2 courses rule
            self.academic_standing = "Academic Probation (CGPA < 1.75 | N-2 Load: Max 12 Cr Hrs)"
        elif cgpa < 2.00:
            self.max_credits = 15
            self.max_courses = 5
            self.academic_standing = "Warning / Below Graduation CGPA (1.75 - 1.99 | Max 15 Cr Hrs)"
        elif cgpa >= 3.00 and extra_approved:
            self.max_credits = 21
            self.max_courses = 7
            self.academic_standing = "Good Standing + PM Extra Course Approved (CGPA >= 3.00 | Max 21 Cr Hrs)"
        else:
            self.max_credits = 18
            self.max_courses = 6
            self.academic_standing = "Good Standing (CGPA >= 2.00 | Standard Load: Max 18 Cr Hrs)"

    def _generate_explanation(self, course, reason_type, details=None):
        """Generate a detailed explanation for a course recommendation or restriction"""
        explanation = {
            'code': course['code'],
            'name': course['name'],
            'credit_hours': course['credit_hours'],
            'type': reason_type,
            'details': details or {}
        }
        self.explanations.append(explanation)
        return explanation

    def _add_recommendation_explanation(self, course, passed_courses, policy_note="Standard Curriculum Progression", is_repeat=False):
        """Add detailed explanation for a recommended course"""
        passed_set = {re.sub(r'\s+', ' ', p.strip()) for p in passed_courses}
        details = {
            'prerequisites_met': [prereq for prereq in course['prerequisites'] if re.sub(r'\s+', ' ', prereq.strip()) in passed_set],
            'corequisites_met': [coreq for coreq in course['corequisites'] if re.sub(r'\s+', ' ', coreq.strip()) in passed_set],
            'semester_match': course['semester_offered'],
            'track_match': course['program_track'],
            'policy_note': policy_note,
            'is_repeat': is_repeat
        }
        return self._generate_explanation(course, 'recommended', details)

    def _add_restriction_explanation(self, course, reason, details=None):
        """Add detailed explanation for a restricted course"""
        return self._generate_explanation(course, 'restricted', {
            'reason': reason,
            **(details or {})
        })

    @Rule(StudentInfo(cgpa=MATCH.cgpa,
                     semester=MATCH.semester,
                     session_type=MATCH.session_type,
                     passed_courses=MATCH.passed,
                     failed_courses=MATCH.failed))
    def recommend_courses(self, cgpa, semester, session_type, passed, failed):
        """Main KRR rule to recommend courses under SZABIST Handbook 2026-27 rules"""
        passed_set = {re.sub(r'\s+', ' ', p.strip()) for p in passed}
        failed_set = {re.sub(r'\s+', ' ', f.strip()) for f in failed}
        completed_credits = self._completed_credits(passed)

        # Priority 1: Retake Previously Failed ('F') Courses First (SZABIST Repeat Policy)
        for course in self.courses:
            code_norm = re.sub(r'\s+', ' ', course['code'].strip())
            if code_norm in failed_set:
                credit_hours = course['credit_hours']
                if len(self.recommended_courses) >= self.max_courses or self.total_credits + credit_hours > self.max_credits:
                    self._add_restriction_explanation(course, 'credit_limit', {
                        'current_credits': self.total_credits,
                        'course_credits': credit_hours,
                        'max_credits': self.max_credits
                    })
                    self.skipped_courses.append({
                        'code': course['code'],
                        'name': course['name'],
                        'reason': f"Failed course repeat exceeds limit ({self.total_credits + credit_hours} > {self.max_credits} cr)"
                    })
                else:
                    self.recommended_courses.append({
                        'code': course['code'],
                        'name': f"{course['name']} [REPEAT]",
                        'credit_hours': credit_hours
                    })
                    self.total_credits += credit_hours
                    self._add_recommendation_explanation(
                        course,
                        passed,
                        policy_note="SZABIST Repeat Policy: Mandatory Priority Retake for 'F' Grade (Better Grade Replaces Previous)",
                        is_repeat=True
                    )

        # Priority 2: Regular / Elective Courses for Current Semester
        for course in self.courses:
            course_code = course['code']
            course_name = course['name']
            credit_hours = course['credit_hours']
            code_norm = re.sub(r'\s+', ' ', course_code.strip())

            if code_norm in passed_set:
                self._add_restriction_explanation(course, 'already_passed', {
                    'semester_passed': 'Previously completed'
                })
                continue

            if code_norm in failed_set:
                continue

            if session_type == "Summer (Remedial)":
                self._add_restriction_explanation(course, 'summer_remedial_only', {
                    'offered_semester': 'Regular Fall/Spring Semester'
                })
                self.skipped_courses.append({
                    'code': course_code,
                    'name': course_name,
                    'reason': "SZABIST Summer Policy: Remedial semester (max 3 courses / 8 cr) prioritizes failed/repeat courses"
                })
                continue

            if not self._is_track_eligible(course['program_track']):
                self._add_restriction_explanation(course, 'track_mismatch', {
                    'current_track': 'BS (AI)',
                    'course_track': course['program_track']
                })
                self.skipped_courses.append({
                    'code': course_code,
                    'name': course_name,
                    'reason': f"Track mismatch - {course['program_track']}"
                })
                continue

            if not self._is_semester_eligible(course['semester_offered'], semester, session_type):
                self._add_restriction_explanation(course, 'semester_mismatch', {
                    'current_semester': semester,
                    'offered_semester': course['semester_offered']
                })
                self.skipped_courses.append({
                    'code': course_code,
                    'name': course_name,
                    'reason': f"Not offered in {semester}"
                })
                continue

            if 'fyp' in course_code.lower() or 'final year project' in course_name.lower():
                if completed_credits < 90:
                    self._add_restriction_explanation(course, 'fyp_credit_shortage', {
                        'completed_credits': completed_credits,
                        'required_credits': 90
                    })
                    self.skipped_courses.append({
                        'code': course_code,
                        'name': course_name,
                        'reason': f"SZABIST FYP Policy: Requires 90 completed credits (Current: {completed_credits})"
                    })
                    continue

            if not self._has_prerequisites(course['prerequisites'], passed):
                missing_prereqs = [p for p in course['prerequisites'] if re.sub(r'\s+', ' ', p.strip()) not in passed_set]
                self._add_restriction_explanation(course, 'missing_prerequisites', {
                    'missing_courses': missing_prereqs,
                    'required_courses': course['prerequisites']
                })
                self.skipped_courses.append({
                    'code': course_code,
                    'name': course_name,
                    'reason': f"Missing prerequisites: {', '.join(missing_prereqs)}"
                })
                continue

            current_recommendation_codes = [r['code'] for r in self.recommended_courses]
            if not self._has_corequisites(course['corequisites'], passed, current_recommendation_codes):
                rec_set = {re.sub(r'\s+', ' ', r.strip()) for r in current_recommendation_codes}
                missing_coreqs = [c for c in course['corequisites']
                                  if re.sub(r'\s+', ' ', c.strip()) not in passed_set and re.sub(r'\s+', ' ', c.strip()) not in rec_set]
                self._add_restriction_explanation(course, 'missing_corequisites', {
                    'missing_courses': missing_coreqs,
                    'required_courses': course['corequisites']
                })
                self.skipped_courses.append({
                    'code': course_code,
                    'name': course_name,
                    'reason': f"Missing corequisites: {', '.join(missing_coreqs)}"
                })
                continue

            if len(self.recommended_courses) >= self.max_courses or self.total_credits + credit_hours > self.max_credits:
                self._add_restriction_explanation(course, 'credit_limit', {
                    'current_credits': self.total_credits,
                    'course_credits': credit_hours,
                    'max_credits': self.max_credits
                })
                self.skipped_courses.append({
                    'code': course_code,
                    'name': course_name,
                    'reason': f"Exceeds SZABIST load limit ({self.total_credits + credit_hours}/{self.max_credits} cr, max {self.max_courses} courses)"
                })
                continue

            self.recommended_courses.append({
                'code': course_code,
                'name': course_name,
                'credit_hours': credit_hours
            })
            self.total_credits += credit_hours
            self._add_recommendation_explanation(course, passed)

    def get_recommendations(self, cgpa, semester, session_type, extra_approved, passed_courses, failed_courses):
        """Get course recommendations"""
        self.reset()
        self.recommended_courses = []
        self.total_credits = 0
        self.max_credits = 0
        self.max_courses = 99
        self.academic_standing = ""
        self.skipped_courses = []
        self.explanations = []

        self.declare(StudentInfo(
            cgpa=cgpa,
            semester=semester,
            session_type=session_type,
            extra_course_approved=extra_approved,
            passed_courses=passed_courses,
            failed_courses=failed_courses
        ))

        self.run()

        return (
            self.recommended_courses,
            self.skipped_courses,
            self.total_credits,
            self.max_credits,
            self.max_courses,
            self.academic_standing,
            self.explanations
        )

# --------------------------
# ADVISOR FUNCTION
# --------------------------
def run_advisor(cgpa, semester, session_type, extra_approved, passed, failed, kb_df):
    """Run the course advisor and return recommendations"""
    system = CourseRecommendationSystem()
    system.load_courses_from_dataframe(kb_df)

    return system.get_recommendations(
        cgpa, semester, session_type, extra_approved, passed, failed
    )

# --------------------------
# CONFIGURATION & LOAD KB
# --------------------------
DEFAULT_KB_PATH = BASE_DIR / "data" / "CE_Cloud.csv"
KB_FILE = os.getenv("KB_FILE", str(DEFAULT_KB_PATH))

@st.cache_data(show_spinner=False)
def load_kb():
    file_path = Path(KB_FILE)
    if not file_path.exists():
        raise FileNotFoundError(f"Knowledge base file '{KB_FILE}' not found.")

    try:
        df = pd.read_csv(file_path)
        df.columns = [col.strip() for col in df.columns]

        df['Credit Hours'] = pd.to_numeric(df['Credit Hours'].fillna(0), errors='coerce')
        df['Credit Hours'] = df['Credit Hours'].fillna(0).astype(int)

        important_cols = ['Course Code', 'Course Name', 'Credit Hours']
        df = df.dropna(subset=important_cols, how='all')

        if df.empty:
            raise ValueError("The knowledge base file is empty after processing.")

        return df
    except Exception as e:
        st.error(f"Error loading knowledge base: {str(e)}")
        raise

try:
    kb_df = load_kb()
except Exception as e:
    st.error(f"❌ Failed to load knowledge base: {e}")
    st.stop()

# --------------------------
# UI - SZABIST HEADER BANNER WITH LOGO
# --------------------------
logo_html = (
    f'<div class="szabist-logo-box"><img src="data:image/png;base64,{LOGO_B64}" alt="SZABIST Logo"></div>'
    if LOGO_B64 else ""
)

st.markdown(f"""
<div class="szabist-banner">
    <div class="szabist-banner-text">
        <div class="szabist-badge-row">
            <span class="szabist-uni-tag">SZABIST University • Karachi Campus</span>
            <span class="szabist-dept-tag">Department of Robotics &amp; Artificial Intelligence</span>
        </div>
        <h1>🎓 BS (AI) Course Registration Advisor</h1>
        <p>Knowledge Representation &amp; Reasoning (KRR) Expert System — Aligned with SZABIST Student Handbook 2026–27</p>
    </div>
    {logo_html}
</div>
""", unsafe_allow_html=True)

# --------------------------
# SIDEBAR - STUDENT INPUT
# --------------------------
if LOGO_B64:
    st.sidebar.markdown(
        f'<div class="sidebar-logo-card"><img src="data:image/png;base64,{LOGO_B64}" alt="SZABIST University"></div>',
        unsafe_allow_html=True
    )

st.sidebar.markdown("## 🏛️ SZABIST Academic Profile")
st.sidebar.caption("Configure student standing & transcript history")

if "cgpa" not in st.session_state:
    st.session_state.cgpa = 0.0
if "semester" not in st.session_state:
    st.session_state.semester = "Semester 1"
if "session_type" not in st.session_state:
    st.session_state.session_type = "Regular (Fall/Spring)"
if "extra_approved" not in st.session_state:
    st.session_state.extra_approved = False
if "passed_courses" not in st.session_state:
    st.session_state.passed_courses = []
if "failed_courses" not in st.session_state:
    st.session_state.failed_courses = []

course_labels = {
    str(row['Course Code']).strip(): f"{str(row['Course Code']).strip()} - {str(row['Course Name']).strip()}"
    for _, row in kb_df.dropna(subset=['Course Code']).iterrows()
}
all_courses = sorted(course_labels.keys())

sb_col1, sb_col2 = st.sidebar.columns(2)
with sb_col1:
    if st.button("🧪 Test Case"):
        st.session_state.cgpa = 3.35
        st.session_state.semester = "Semester 5"
        st.session_state.session_type = "Regular (Fall/Spring)"
        st.session_state.extra_approved = False
        st.session_state.passed_courses = [
            c for c in [
                "CSC 1103", "CSCL 1103", "CSC 1102", "CSC 1208",
                "CSCL 1208", "CSC 3206", "CSCL 3206", "AIC 2401", "AICL 2401"
            ] if c in all_courses
        ]
        st.session_state.failed_courses = []
        st.rerun()

with sb_col2:
    if st.button("🔄 Reset"):
        st.session_state.cgpa = 0.0
        st.session_state.semester = "Semester 1"
        st.session_state.session_type = "Regular (Fall/Spring)"
        st.session_state.extra_approved = False
        st.session_state.passed_courses = []
        st.session_state.failed_courses = []
        st.rerun()

st.sidebar.markdown("---")

cgpa = st.sidebar.number_input(
    "Current CGPA (0.00 - 4.00)",
    min_value=0.0,
    max_value=4.0,
    step=0.01,
    key="cgpa"
)

session_type = st.sidebar.selectbox(
    "Academic Session",
    ["Regular (Fall/Spring)", "Summer (Remedial)"],
    key="session_type"
)

semester = st.sidebar.selectbox(
    "Target Semester",
    ["Semester 1", "Semester 2", "Semester 3", "Semester 4", "Semester 5", "Semester 6", "Semester 7", "Semester 8"],
    key="semester"
)

extra_approved = False
if cgpa >= 3.00 and session_type == "Regular (Fall/Spring)":
    extra_approved = st.sidebar.checkbox(
        "PM Approval for 1 Extra Course (CGPA >= 3.00)",
        key="extra_approved"
    )

st.session_state.failed_courses = [
    c for c in st.session_state.failed_courses if c not in st.session_state.passed_courses
]

passed = st.sidebar.multiselect(
    "✅ Passed Courses",
    options=all_courses,
    format_func=lambda code: course_labels.get(code, code),
    key="passed_courses"
)

failed_options = [c for c in all_courses if c not in passed]
st.session_state.failed_courses = [
    c for c in st.session_state.failed_courses if c in failed_options
]

failed = st.sidebar.multiselect(
    "❌ Failed Courses ('F' Grade — Priority Repeat)",
    options=failed_options,
    format_func=lambda code: course_labels.get(code, code),
    key="failed_courses"
)

if cgpa > 0:
    st.sidebar.markdown("---")
    if session_type == "Summer (Remedial)":
        st.sidebar.info("☀️ **Summer Remedial:** Max 3 courses / 8 credit hours (Non-probation semester).")
    elif cgpa < 1.75:
        st.sidebar.error("⚠️ **Probation (CGPA < 1.75):** N-2 load allowed (Max 12 Cr Hrs). Raise CGPA >= 1.75 to avoid dismissal.")
    elif cgpa < 2.00:
        st.sidebar.warning("⚠️ **Warning (1.75 - 1.99):** Above probation, but 2.00 CGPA required for graduation.")
    elif cgpa >= 3.00 and extra_approved:
        st.sidebar.success("✅ **Good Standing + PM Approval:** Up to 21 credit hours (1 extra course).")
    else:
        st.sidebar.success("✅ **Good Standing (CGPA >= 2.00):** Standard load up to 18 credit hours.")

# --------------------------
# MAIN - RECOMMENDATION SECTION
# --------------------------
evaluate_clicked = st.sidebar.button("🚀 Evaluate & Recommend")

if evaluate_clicked or cgpa > 0:
    if not (0.0 <= cgpa <= 4.0):
        st.error("❌ CGPA must be between 0.00 and 4.00")
    elif cgpa == 0.0:
        st.warning("⚠️ Please enter your CGPA in the sidebar to evaluate SZABIST registration rules.")
    else:
        with st.spinner("🔄 Evaluating SZABIST BS (AI) Handbook 2026–27 rules..."):
            try:
                (
                    recommendations,
                    skipped_courses,
                    total_credits,
                    max_credits,
                    max_courses,
                    academic_standing,
                    explanations
                ) = run_advisor(cgpa, semester, session_type, extra_approved, passed, failed, kb_df)

                st.markdown(
                    f'<div class="policy-bar">🏛️ <strong>Active SZABIST Policy &amp; Standing:</strong> {academic_standing}</div>',
                    unsafe_allow_html=True
                )

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("📊 Recommended Load", f"{total_credits} Cr")
                with col2:
                    st.metric("🎯 SZABIST Ceiling", f"{max_credits} Cr")
                with col3:
                    st.metric("📚 Courses Selected", f"{len(recommendations)} / {max_courses}")
                with col4:
                    st.metric("⏳ Remaining Allowance", f"{max_credits - total_credits} Cr")

                progress_ratio = min(total_credits / max_credits, 1.0) if max_credits > 0 else 0.0
                st.progress(progress_ratio, text=f"Credit Utilization: {total_credits} of {max_credits} allowed credit hours ({int(progress_ratio * 100)}%)")

                tab_rec, tab_rest, tab_kb = st.tabs([
                    f"✅ Recommended Courses ({len(recommendations)})",
                    f"🚫 Restricted / Audit Log ({len(skipped_courses)})",
                    f"📖 BS (AI) Curriculum Catalog ({len(kb_df)})"
                ])

                with tab_rec:
                    if not recommendations:
                        st.warning("⚠️ No courses could be recommended based on your current profile and SZABIST academic rules.")
                    else:
                        for exp in explanations:
                            if exp['type'] == 'recommended':
                                is_rep = exp['details'].get('is_repeat', False)
                                title_suffix = " [MANDATORY REPEAT]" if is_rep else ""
                                with st.expander(f"✅ {exp['code']} — {exp['name']} ({exp['credit_hours']} Cr Hrs){title_suffix}", expanded=True):
                                    st.write(f"**SZABIST Policy Rule:** {exp['details'].get('policy_note', 'Standard Progression')}")
                                    meta_c1, meta_c2 = st.columns(2)
                                    with meta_c1:
                                        st.write(f"**Semester Offered:** {exp['details']['semester_match']}")
                                        if exp['details']['prerequisites_met']:
                                            st.write(f"**Prerequisites Met:** {', '.join(exp['details']['prerequisites_met'])}")
                                        else:
                                            st.write("**Prerequisites Met:** None required")
                                    with meta_c2:
                                        st.write(f"**Program / Track:** {exp['details']['track_match']}")
                                        if exp['details']['corequisites_met']:
                                            st.write(f"**Co-requisites Met:** {', '.join(exp['details']['corequisites_met'])}")

                                    course_info = kb_df[kb_df['Course Code'] == exp['code']].iloc[0]
                                    st.caption(f"**Course Description:** {course_info['Description']}")

                with tab_rest:
                    restricted_exps = [e for e in explanations if e['type'] == 'restricted']
                    if not restricted_exps:
                        st.info("No courses were restricted for the selected criteria.")
                    else:
                        for exp in restricted_exps:
                            with st.expander(f"❌ {exp['code']} — {exp['name']} ({exp['credit_hours']} Cr Hrs)"):
                                reason = exp['details']['reason']
                                if reason == 'already_passed':
                                    st.success("✅ Course already completed")
                                elif reason == 'summer_remedial_only':
                                    st.info("☀️ Summer session is remedial only — prioritize failed/repeat courses")
                                elif reason == 'track_mismatch':
                                    st.error("❌ Track mismatch")
                                    st.write(f"**Required Track:** {exp['details']['course_track']}")
                                elif reason == 'semester_mismatch':
                                    st.error("❌ Not offered in selected semester")
                                    st.write(f"**Offered in:** {exp['details']['offered_semester']}")
                                elif reason == 'fyp_credit_shortage':
                                    st.error("❌ SZABIST FYP Credit Requirement Not Met")
                                    st.write(f"**Completed Credits:** {exp['details']['completed_credits']} / {exp['details']['required_credits']} required")
                                elif reason == 'missing_prerequisites':
                                    st.error("❌ Missing prerequisites")
                                    for course in exp['details']['required_courses']:
                                        st.write(f"- {course}")
                                elif reason == 'missing_corequisites':
                                    st.error("❌ Missing corequisites")
                                    for course in exp['details']['required_courses']:
                                        st.write(f"- {course}")
                                elif reason == 'credit_limit':
                                    st.error("❌ Exceeds SZABIST credit/course limit")
                                    st.write(f"**Current Credits:** {exp['details']['current_credits']} | **Max Allowed:** {exp['details']['max_credits']}")

                with tab_kb:
                    st.dataframe(kb_df, use_container_width=True, hide_index=True)

                if recommendations:
                    recommended_codes = [rec['code'] for rec in recommendations]
                    export_df = kb_df[kb_df['Course Code'].isin(recommended_codes)].copy()

                    export_df['Recommended'] = 'Yes'
                    export_df['Total Credits'] = total_credits
                    export_df['Credit Limit'] = max_credits
                    export_df['Remaining Credits'] = max_credits - total_credits
                    export_df['Student CGPA'] = cgpa
                    export_df['Current Semester'] = semester
                    export_df['Academic Standing'] = academic_standing

                    export_columns = [
                        'Course Code', 'Course Name', 'Credit Hours', 'Description',
                        'Prerequisites', 'Co-requisites', 'Program/Track', 'Semester Offered',
                        'Recommended', 'Total Credits', 'Credit Limit', 'Remaining Credits',
                        'Student CGPA', 'Current Semester', 'Academic Standing'
                    ]
                    export_df = export_df[export_columns]

                    csv_export = export_df.to_csv(index=False)
                    st.markdown("---")
                    st.download_button(
                        label="📥 Download Official SZABIST Study Plan (CSV)",
                        data=csv_export,
                        file_name=f"szabist_bsai_study_plan_{semester.replace(' ', '_')}_{cgpa}.csv",
                        mime="text/csv"
                    )

            except Exception as e:
                st.error(f"❌ Error generating recommendations: {e}")
                st.exception(e)
else:
    st.markdown("""
    <div class="welcome-card">
        <h3>👋 Welcome to the SZABIST BS (AI) Course Registration Advisor</h3>
        <p>Use the <strong>SZABIST Academic Profile</strong> panel on the left to enter a student's CGPA, target semester, session type, and completed/failed courses—or click <strong>🧪 Test Case</strong> for an instant demonstration.</p>
        <ul>
            <li><strong>Probation Enforcement (CGPA &lt; 1.75):</strong> Automatically caps registration at <strong>N − 2 load (12 credit hours)</strong>.</li>
            <li><strong>Repeat Priority Policy:</strong> Flags previously failed (<code>F</code>) courses for mandatory priority retake.</li>
            <li><strong>Extra Course Rule (CGPA ≥ 3.00):</strong> Unlocks up to <strong>21 credit hours</strong> with Program Manager approval.</li>
            <li><strong>Summer Remedial Policy:</strong> Enforces the <strong>3-course / 8-credit hour</strong> remedial ceiling.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    with st.expander(f"📖 Preview Complete BS (AI) Knowledge Base ({len(kb_df)} Courses)"):
        st.dataframe(kb_df, use_container_width=True, hide_index=True)

# --------------------------
# FOOTER
# --------------------------
st.markdown("""
<div class="szabist-footer">
    <strong>SZABIST University</strong> • Department of Robotics &amp; Artificial Intelligence (Karachi Campus)<br>
    Powered by <strong>Experta KRR Engine</strong> | Aligned with <em>SZABIST Student Handbook 2026–27</em>
</div>
""", unsafe_allow_html=True)