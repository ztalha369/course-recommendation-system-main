# --------------------------
# File: app.py
# --------------------------

import streamlit as st
import pandas as pd
from pathlib import Path
import os
import re
from experta import *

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
            'type': reason_type,
            'details': details or {}
        }
        self.explanations.append(explanation)
        return explanation

    def _add_recommendation_explanation(self, course, passed_courses, policy_note="Standard Curriculum Progression"):
        """Add detailed explanation for a recommended course"""
        passed_set = {re.sub(r'\s+', ' ', p.strip()) for p in passed_courses}
        details = {
            'prerequisites_met': [prereq for prereq in course['prerequisites'] if re.sub(r'\s+', ' ', prereq.strip()) in passed_set],
            'corequisites_met': [coreq for coreq in course['corequisites'] if re.sub(r'\s+', ' ', coreq.strip()) in passed_set],
            'semester_match': course['semester_offered'],
            'track_match': course['program_track'],
            'policy_note': policy_note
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
                        policy_note="SZABIST Repeat Policy: Mandatory Priority Retake for 'F' Grade (Better Grade Replaces Previous)"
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
# CONFIGURATION
# --------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_KB_PATH = BASE_DIR / "data" / "CE_Cloud.csv"
KB_FILE = os.getenv("KB_FILE", str(DEFAULT_KB_PATH))

# --------------------------
# LOAD KNOWLEDGE BASE
# --------------------------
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
# UI - HEADER
# --------------------------
st.title("📘 BS (AI) Course Registration Advisor")
st.subheader("🎓 SZABIST University — Department of Robotics & Artificial Intelligence")

st.info(f"📊 Knowledge Base: {len(kb_df)} BS (AI) courses loaded | Rules aligned with SZABIST Student Handbook 2026–27")

# --------------------------
# SIDEBAR - STUDENT INPUT
# --------------------------
st.sidebar.header("🧑‍🎓 Student Information")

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

if st.sidebar.button("🧪 Load Test Case"):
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

cgpa = st.sidebar.number_input(
    "Enter your CGPA",
    min_value=0.0,
    max_value=4.0,
    step=0.01,
    key="cgpa"
)

session_type = st.sidebar.selectbox(
    "Semester Session Type",
    ["Regular (Fall/Spring)", "Summer (Remedial)"],
    key="session_type"
)

semester = st.sidebar.selectbox(
    "Current Semester",
    ["Semester 1", "Semester 2", "Semester 3", "Semester 4", "Semester 5", "Semester 6", "Semester 7", "Semester 8"],
    key="semester"
)

extra_approved = False
if cgpa >= 3.00 and session_type == "Regular (Fall/Spring)":
    extra_approved = st.sidebar.checkbox(
        "PM Approval for 1 Additional Course (CGPA >= 3.00)",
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
    if session_type == "Summer (Remedial)":
        st.sidebar.info("☀️ Summer Remedial Policy: Max 3 courses / 8 credit hours (Non-probation semester).")
    elif cgpa < 1.75:
        st.sidebar.error("⚠️ SZABIST Probation Policy (CGPA < 1.75): N-2 course load allowed (Max 12 credit hours). Must raise CGPA >= 1.75 to avoid 2nd probation / dismissal.")
    elif cgpa < 2.00:
        st.sidebar.warning("⚠️ Warning (1.75 <= CGPA < 2.00): Above probation threshold, but minimum 2.00 CGPA is required for BS (AI) degree completion.")
    elif cgpa >= 3.00 and extra_approved:
        st.sidebar.success("✅ Good Standing + PM Approval: Up to 21 credit hours (1 additional course allowed).")
    else:
        st.sidebar.success("✅ Good Standing (CGPA >= 2.00): Standard load up to 18 credit hours.")

# --------------------------
# MAIN - RECOMMENDATION SECTION
# --------------------------
if st.sidebar.button("Get Recommendations") or cgpa > 0:
    if not (0.0 <= cgpa <= 4.0):
        st.error("❌ CGPA must be between 0.0 and 4.0")
    elif cgpa == 0.0:
        st.warning("⚠️ Please enter your CGPA to get recommendations")
    else:
        with st.spinner("🔄 Evaluating SZABIST BS (AI) Handbook rules..."):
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

                st.caption(f"**Active SZABIST Policy Rule:** {academic_standing}")

                if not recommendations:
                    st.warning("⚠️ No courses could be recommended based on your profile and SZABIST academic rules.")

                    if explanations:
                        st.subheader("📋 Course Analysis")
                        for exp in explanations:
                            if exp['type'] == 'restricted':
                                with st.expander(f"❌ {exp['code']} - {exp['name']}"):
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
                else:
                    st.success("✅ Recommended Courses:")

                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("📊 Total Credits", total_credits)
                    with col2:
                        st.metric("🎯 Credit Limit", max_credits)
                    with col3:
                        st.metric("📚 Courses", f"{len(recommendations)} / {max_courses}")
                    with col4:
                        st.metric("⏳ Remaining Cr", max_credits - total_credits)

                    st.subheader("📚 Recommended Courses with Explanations")
                    for exp in explanations:
                        if exp['type'] == 'recommended':
                            with st.expander(f"✅ {exp['code']} - {exp['name']}"):
                                st.write(f"**SZABIST Policy Rule:** {exp['details'].get('policy_note', 'Standard Progression')}")
                                if exp['details']['prerequisites_met']:
                                    st.write("✅ **Prerequisites met:**")
                                    for prereq in exp['details']['prerequisites_met']:
                                        st.write(f"- {prereq}")
                                if exp['details']['corequisites_met']:
                                    st.write("✅ **Corequisites met:**")
                                    for coreq in exp['details']['corequisites_met']:
                                        st.write(f"- {coreq}")
                                st.write(f"✅ **Semester match:** {exp['details']['semester_match']}")
                                st.write(f"✅ **Track match:** {exp['details']['track_match']}")

                                course_info = kb_df[kb_df['Course Code'] == exp['code']].iloc[0]
                                st.write(f"**Description:** {course_info['Description']}")

                    if skipped_courses:
                        st.subheader("📋 Courses Not Recommended")
                        for exp in explanations:
                            if exp['type'] == 'restricted':
                                with st.expander(f"❌ {exp['code']} - {exp['name']}"):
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
                    st.download_button(
                        label="📥 Download Detailed Recommendations as CSV",
                        data=csv_export,
                        file_name=f"szabist_bsai_recommendations_{semester.replace(' ', '_')}_{cgpa}.csv",
                        mime="text/csv"
                    )

            except Exception as e:
                st.error(f"❌ Error generating recommendations: {e}")
                st.exception(e)

# --------------------------
# FOOTER
# --------------------------
st.markdown("---")
st.markdown("🤖 **Powered by Experta Knowledge Engine** | 🎓 **SZABIST BS (AI) Student Handbook 2026–27 Policy Advisor**")