# 📘 BS (AI) Course Registration Advisor — SZABIST University

A Knowledge Representation and Reasoning (KRR) rule-based expert system built with **Python**, **Experta**, and **Streamlit** to automate and validate semester course registration for the **Bachelor of Science in Artificial Intelligence (BS AI)** program at **SZABIST University** (aligned with the *SZABIST Student Handbook 2026–27*).

---

## 👨‍💻 Author

- **Name:** Talha Zubair
- **Program:** Bachelor of Science in Artificial Intelligence (BS AI)
- **Institution:** SZABIST University, Karachi Campus

---

## 🎯 Key Features

- **Rule-Based Inference Engine (`experta`):** Uses forward-chaining production rules (`@Rule` and `Fact` assertions) to evaluate student academic records against university policies.
- **SZABIST Student Handbook 2026–27 Policy Enforcement:**
  - **Academic Probation (`CGPA < 1.75`):** Enforces reduced `N - 2` course load (maximum **12 credit hours / 4 courses**).
  - **Warning Standing (`1.75 <= CGPA < 2.00`):** Caps load at **15 credit hours** while flagging the **2.00 CGPA** degree completion requirement.
  - **Good Standing (`CGPA >= 2.00`):** Standard semester ceiling of **18 credit hours (6 courses)**.
  - **Additional Course Rule (`CGPA >= 3.00`):** Supports Program Manager approval for **1 extra course** (up to **21 credit hours**).
  - **Summer Remedial Session:** Enforces the **maximum 3 courses / 8 credit hours** remedial limit without affecting probation status.
  - **Failed (`F`) Course Priority:** Automatically prioritizes previously failed courses for mandatory retake before recommending new courses.
  - **FYP Eligibility Check:** Verifies completion of at least **90 credit hours** before allowing Final Year Project registration.
- **Prerequisite & Co-requisite Validation:** Ensures all prerequisite courses are passed and lab/theory co-requisites are either passed or registered concurrently.
- **Interactive UI & CSV Export:** Displays course codes alongside full course titles, provides transparent rule-based explanations for every recommended or restricted course, and exports the final study plan to CSV.

---

## 🏗️ Project Structure

- `data/CE_Cloud.csv` — BS (AI) curriculum knowledge base (85 courses)
- `src/app.py` — Experta KRR engine + Streamlit web interface
- `requirements.txt` — Python dependencies
- `.gitignore` — Ignored local environment and cache files
- `README.md` — Project documentation

---

## ⚙️ Installation & Setup

1. Clone the repository:

    git clone https://github.com/<your-username>/<your-repo-name>.git
    cd <your-repo-name>

2. Create and activate a virtual environment (optional):

    python -m venv venv
    venv\Scripts\activate

3. Install dependencies:

    pip install -r requirements.txt

4. Run the Streamlit application:

    streamlit run src/app.py

---

## 🧠 KRR Architecture Overview

- **Facts (`StudentInfo`, `Course`):** Represent student CGPA, current semester, session type (`Regular` vs. `Summer`), passed courses, failed courses, and curriculum metadata.
- **Production Rules (`CourseRecommendationSystem`):**
  - `apply_szabist_handbook_policy`: Determines academic standing, maximum credit hours, and course count ceilings.
  - `recommend_courses`: Evaluates repeat priority, track eligibility, semester offering, FYP credit thresholds, prerequisites, co-requisites, and credit caps.
- **Explainability Module:** Logs structured justification (`recommended` vs. `restricted`) for every course in the catalog so students and advisors can audit every decision.

---

## 🛠️ Tech Stack

- **Language:** Python 3
- **Expert System / KRR Engine:** `experta`
- **Web Interface:** `streamlit`
- **Data Processing:** `pandas`
