def process_analytics(students):
    """Processes raw student records into structured data for Chart.js"""
    if not students:
        return {}

    # 1. Pass vs Fail
    pass_count = sum(1 for s in students if s['result'] == 'Pass')
    fail_count = len(students) - pass_count

    # 2. Grade Distribution
    grades = {"A+": 0, "A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
    for s in students:
        if s['grade'] in grades:
            grades[s['grade']] += 1

    # 3. Department Performance (Average Marks)
    dept_totals = {}
    dept_counts = {}
    for s in students:
        dept = s['department']
        dept_totals[dept] = dept_totals.get(dept, 0) + s['average']
        dept_counts[dept] = dept_counts.get(dept, 0) + 1
    
    dept_labels = list(dept_totals.keys())
    dept_averages = [round(dept_totals[d] / dept_counts[d], 2) for d in dept_labels]

    # 4. Subject-wise Averages
    total_students = len(students)
    subj_avgs = {
        "Maths": sum(s['maths'] for s in students) / total_students if total_students > 0 else 0,
        "Physics": sum(s['physics'] for s in students) / total_students if total_students > 0 else 0,
        "Chemistry": sum(s['chemistry'] for s in students) / total_students if total_students > 0 else 0,
        "English": sum(s['english'] for s in students) / total_students if total_students > 0 else 0,
        "CS": sum(s['cs'] for s in students) / total_students if total_students > 0 else 0
    }

    # 5. Top 10 Performers student list 
    sorted_students = sorted(students, key=lambda x: x['total'], reverse=True)[:10]
    top_names = [s['name'] for s in sorted_students]
    top_marks = [s['total'] for s in sorted_students]

    # 6. Scatter Data: Attendance vs Average
    att_vs_avg = [{"x": s['attendance'], "y": s['average']} for s in students]

    # 7. Scatter Data: Study Hours vs Average
    study_vs_avg = [{"x": s['study_hours'], "y": s['average']} for s in students]

    # 8. Line Chart: Average Marks by Year
    years = ['1st', '2nd', '3rd', '4th']
    year_totals = {y: 0 for y in years}
    year_counts = {y: 0 for y in years}
    for s in students:
        y = s.get('year')
        if y in year_totals:
            year_totals[y] += s['average']
            year_counts[y] += 1
            
    year_averages = [round(year_totals[y] / year_counts[y], 2) if year_counts[y] > 0 else 0 for y in years]
    line_year = {"labels": years, "data": year_averages}

    # 9. Histogram: Marks Distribution
    bins_labels = ["0-10", "11-20", "21-30", "31-40", "41-50", "51-60", "61-70", "71-80", "81-90", "91-100"]
    hist_marks_data = [0] * 10
    for s in students:
        avg = s['average']
        idx = min(int(max(0, avg - 0.1) // 10), 9) if avg > 0 else 0
        hist_marks_data[idx] += 1
    hist_marks = {"labels": bins_labels, "data": hist_marks_data}

    # 10. Histogram: Attendance Distribution
    hist_att_data = [0] * 10
    for s in students:
        att = s['attendance']
        idx = min(int(max(0, att - 0.1) // 10), 9) if att > 0 else 0
        hist_att_data[idx] += 1
    hist_att = {"labels": bins_labels, "data": hist_att_data}

    # 11. Line Chart: Monthly Test Performance (Simulated)
    base_internal = sum(s['internal'] for s in students) / total_students if total_students > 0 else 50
    line_monthly = {
        "labels": ["Month 1", "Month 2", "Month 3", "Month 4", "Current"],
        "data": [
            round(base_internal * 0.85, 2), 
            round(base_internal * 0.88, 2), 
            round(base_internal * 0.92, 2), 
            round(base_internal * 0.95, 2), 
            round(base_internal, 2)
        ]
    }

    # FIXED RETURN STRUCTURING MATCHING CLIENT RENDERING PARSERS
    return {
        "pass_fail": [pass_count, fail_count],
        "grades": {"labels": list(grades.keys()), "data": list(grades.values())},
        "departments": {"labels": dept_labels, "data": dept_averages},
        "subjects": {"labels": list(subj_avgs.keys()), "data": list(subj_avgs.values())},
        "top_10": {"labels": top_names, "data": top_marks},
        "scatter_att": att_vs_avg,
        "scatter_study": study_vs_avg,
        "line_year": line_year,
        "line_monthly": line_monthly,
        "hist_marks": hist_marks,
        "hist_att": hist_att
    }