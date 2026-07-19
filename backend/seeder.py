import pandas as pd
from datetime import datetime
import os
import random
from app import app, db
from models import User, Performance, Attendance, Prediction

def seed_database():
    with app.app_context():
        # Recreate DB
        db.drop_all()
        db.create_all()
        
        # Add Admin
        admin = User(name='System Admin', username='admin', password='password', role='admin')
        db.session.add(admin)

        if not os.path.exists('student_data.csv'):
            print("No student_data.csv found. Creating blank users instead.")
            student_mock = User(name='Test Student', username='student', password='password', role='student')
            db.session.add(student_mock)
            db.session.commit()
            return

        df = pd.read_csv('student_data.csv')
        print(f"Loading {len(df)} records into SQLite...")
        
        user_cache = {}
        for student_id in df['student_id'].unique():
            # Create a user
            name_suffix = f"Student {int(student_id)}"
            user = User(
                name=name_suffix,
                username=f"student{int(student_id)}",
                password="password",
                role="student"
            )
            db.session.add(user)
            user_cache[student_id] = user

        db.session.commit() # Get IDs

        # Load performance & attendance
        # Group by student and day for attendance tracking 
        for index, row in df.iterrows():
            u = user_cache[row['student_id']]
            
            # Parse timestamp robustly using pandas
            ts = pd.to_datetime(row['timestamp']).to_pydatetime()
            
            p = Performance(
                student_id=u.id,
                topic=row['skill_name'],
                score=float(row['correct']),
                difficulty=float(row['difficulty']),
                study_time=int(row['study_time_mins']),
                timestamp=ts
            )
            db.session.add(p)
            
            # Record an attendance metric per day (pseudo random but tying to row's attendance rate)
            # Since the generator created daily iterations, let's just log every few rows as an attendance check
            if index % 5 == 0:
                a = Attendance(
                    student_id=u.id,
                    date=ts,
                    percentage=float(row['attendance_rate'])
                )
                db.session.add(a)

        db.session.commit()
        print("Database seeding complete!")

if __name__ == '__main__':
    seed_database()
