import pandas as pd
import numpy as np

def analyze_student(df, student_id):
    """
    Returns statistics and analysis for a given student
    """
    student_data = df[df['student_id'] == student_id].sort_values('timestamp')
    if student_data.empty:
        return None
        
    avg_attendance = student_data['attendance_rate'].mean()
    avg_score = student_data['correct'].mean() * 100
    
    # Calculate attendance impact
    # Split into high and low attendance days
    high_att_days = student_data[student_data['attendance_rate'] >= 75]
    low_att_days = student_data[student_data['attendance_rate'] < 75]
    
    score_high_att = high_att_days['correct'].mean() * 100 if not high_att_days.empty else None
    score_low_att = low_att_days['correct'].mean() * 100 if not low_att_days.empty else None
    
    # Identify weakest skills
    skill_perf = student_data.groupby('skill_name').agg({
        'correct': 'mean',
        'difficulty': 'mean',
        'attendance_rate': 'mean'
    }).reset_index()
    
    weakest_skills = skill_perf.sort_values('correct').head(3)
    
    # Calculate "At Risk" metric
    # At risk if avg_score < 50% OR attendance is dropping and recent scores are low
    recent_data = student_data.tail(10)
    recent_score = recent_data['correct'].mean() * 100
    recent_att = recent_data['attendance_rate'].mean()
    
    is_at_risk = recent_score < 55 or recent_att < 70
    
    return {
        'avg_attendance': avg_attendance,
        'avg_score': avg_score,
        'recent_score': recent_score,
        'recent_attendance': recent_att,
        'score_when_high_attendance': score_high_att,
        'score_when_low_attendance': score_low_att,
        'weakest_skills': weakest_skills.to_dict('records'),
        'is_at_risk': is_at_risk,
        'total_study_time': student_data['study_time_mins'].sum() / 60.0 # in hours
    }

def get_population_stats(df):
    """
    Returns aggregate stats for the whole population to compare a student against.
    """
    avg_score = df['correct'].mean() * 100
    avg_attendance = df['attendance_rate'].mean()
    
    return {
        'pop_avg_score': avg_score,
        'pop_avg_attendance': avg_attendance
    }
