import pandas as pd
import numpy as np
import random
import os

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

NUM_STUDENTS = 200
INTERACTIONS_PER_STUDENT = 50
SKILLS = {
    0: "Algebra Basics",
    1: "Linear Equations",
    2: "Geometry: Angles",
    3: "Geometry: Triangles",
    4: "Trigonometry",
    5: "Calculus: Limits",
    6: "Calculus: Derivatives"
}

def generate_synthetic_data(output_path="student_data.csv"):
    print(f"Generating synthetic data for {NUM_STUDENTS} students...")
    records = []
    
    for student_id in range(NUM_STUDENTS):
        # Base stats for the student
        base_aptitude = np.random.normal(0.5, 0.2) # Base chance of answering correct
        base_aptitude = np.clip(base_aptitude, 0.1, 0.9)
        
        # Determine attendance profile (e.g., 70% of students have good attendance)
        if random.random() > 0.3:
            attendance_baseline = np.random.normal(90, 5) # good attendance
        else:
            attendance_baseline = np.random.normal(60, 15) # poor attendance
        attendance_baseline = np.clip(attendance_baseline, 10, 100)
            
        current_skill_idx = 0
        study_habit_multiplier = np.random.normal(1.0, 0.2) # How effective their study time is
        
        for interaction_idx in range(INTERACTIONS_PER_STUDENT):
            # Move through skills sequentially but with some repetition
            skill_id = current_skill_idx
            if random.random() > 0.7 and current_skill_idx < len(SKILLS) - 1:
                current_skill_idx += 1
            elif random.random() > 0.9 and current_skill_idx > 0:
                current_skill_idx -= 1
                
            skill_name = SKILLS[skill_id]
            
            # Difficulty increases with skill id generally, plus some random noise
            difficulty = np.clip(np.random.normal(skill_id/len(SKILLS) * 4 + 1, 0.5), 1, 5)
            
            # Daily attendance might fluctuate slightly around baseline
            daily_attendance = np.clip(np.random.normal(attendance_baseline, 5), 0, 100)
            
            # Study time (minutes)
            study_time = int(np.clip(np.random.normal(30 * study_habit_multiplier, 15), 0, 120))
            
            # Calculate probability of correct answer
            # High attendance provides a boost to aptitude, low provides penalty
            attendance_factor = (daily_attendance - 75) / 100.0 # Shift so 75% is neutral
            
            # Difficulty factor (higher difficulty reduces probability)
            difficulty_factor = -((difficulty - 3) / 10.0) 
            
            # Study time factor (more study time increases probability marginally)
            study_factor = min(study_time / 200.0, 0.3)
            
            # Learning effect: slightly better over time
            learning_factor = (interaction_idx / INTERACTIONS_PER_STUDENT) * 0.2
            
            prob_correct = base_aptitude + attendance_factor + difficulty_factor + study_factor + learning_factor
            prob_correct = np.clip(prob_correct, 0.05, 0.95)
            
            correct = 1 if random.random() < prob_correct else 0
            
            records.append({
                "student_id": student_id,
                "timestamp": f"2023-10-01 10:00:00", # Dummy timestamp, not used for sequence modeling since we have order
                "skill_id": skill_id,
                "skill_name": skill_name,
                "difficulty": round(difficulty, 2),
                "study_time_mins": study_time,
                "attendance_rate": round(daily_attendance, 1),
                "correct": correct
            })
            
    df = pd.DataFrame(records)
    
    # Add a simple timestamp progression
    df['timestamp'] = pd.to_datetime('2023-09-01') + pd.to_timedelta(df.groupby('student_id').cumcount() * 1, unit='D')
    
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df)} interaction logs to {output_path}")

if __name__ == "__main__":
    generate_synthetic_data()
