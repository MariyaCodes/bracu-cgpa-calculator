import streamlit as st
import numpy as np
from sklearn.linear_model import LinearRegression

st.title("BRACU CGPA Calculator & Forecast (Web Version)")

GRADE_POINTS = {
    'A+': 4.0, 'A': 4.0, 'A-': 3.7,
    'B+': 3.3, 'B': 3.0, 'B-': 2.7,
    'C+': 2.3, 'C': 2.0, 'C-': 1.7,
    'D+': 1.3, 'D': 1.0, 'D-': 0.7,
    'F': 0.0
}

def calculate_gpa(grades, credits):
    total_points = sum(GRADE_POINTS[g] * c for g, c in zip(grades, credits))
    total_credits = sum(credits)
    return round(total_points / total_credits, 3) if total_credits > 0 else 0

def calculate_cgpa(semester_gpas, semester_credits):
    total_gpa = sum(g * c for g, c in zip(semester_gpas, semester_credits))
    total_credits = sum(semester_credits)
    return round(total_gpa / total_credits, 3) if total_credits > 0 else 0

def forecast_future_cgpa(past_cgpas, semesters_total=12):
    if len(past_cgpas) < 2:
        # Not enough data to forecast; repeat last actual CGPA
        return past_cgpas + [min(past_cgpas[-1], 4.0)] * (semesters_total - len(past_cgpas)) if past_cgpas else [0]*semesters_total

    X = np.array(range(1, len(past_cgpas)+1)).reshape(-1, 1)
    y = np.array(past_cgpas)
    model = LinearRegression().fit(X, y)
    future_semesters = np.array(range(len(past_cgpas)+1, semesters_total+1)).reshape(-1, 1)
    predictions = model.predict(future_semesters)
    predictions = np.clip(predictions, 0, 4.0)  # ensure forecast never exceeds 4.0

    all_cgpas = np.concatenate((y, predictions))
    # Round for display
    return [round(float(cgpa), 3) for cgpa in all_cgpas]


semesters_total = 12
completed_semesters = st.number_input("Number of completed semesters:", min_value=1, max_value=12, value=1)

semester_gpas = []
semester_credits = []
past_cgpas = []

for sem in range(completed_semesters):
    st.subheader(f"Semester {sem+1}")
    num_courses = st.number_input(f"Number of courses for semester {sem+1}:", min_value=1, key=f"num_courses_{sem}")
    grades = []
    credits = []
    for course in range(int(num_courses)):
        col1, col2 = st.columns([2,1])
        grade = col1.selectbox(
            f"Select grade for course {course+1} (Semester {sem+1}):",
            list(GRADE_POINTS.keys()),
            key=f"grade_{sem}_{course}"
        )
        credit = col2.number_input(
            f"Credit hours for course {course+1} (Semester {sem+1}):",
            min_value=0.5,
            step=0.5,
            key=f"credit_{sem}_{course}"
        )
        grades.append(grade)
        credits.append(credit)
    gpa = calculate_gpa(grades, credits)
    semester_gpas.append(gpa)
    semester_credits.append(sum(credits))
    current_cgpa = calculate_cgpa(semester_gpas, semester_credits)
    past_cgpas.append(current_cgpa)
    st.info(f"GPA for semester {sem+1}: {gpa}")
    st.info(f"CGPA after semester {sem+1}: {current_cgpa}")

if completed_semesters >= 1:
    forecasted_cgpas = forecast_future_cgpa(past_cgpas, semesters_total)
    st.subheader("CGPA Forecast for All Semesters")
    for sem_num, cgpa in enumerate(forecasted_cgpas, 1):
        status = "Actual" if sem_num <= completed_semesters else "Forecast"
        st.write(f"Semester {sem_num}: **{status} CGPA = {cgpa}**")
