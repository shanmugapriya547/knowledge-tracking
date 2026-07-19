from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False) # In real app, hash this
    role = db.Column(db.String(20), default='student') # 'student' or 'admin'
    
    # Relationships
    performance = db.relationship('Performance', backref='student', lazy=True)
    attendance = db.relationship('Attendance', backref='student', lazy=True)
    predictions = db.relationship('Prediction', backref='student', lazy=True)

class Performance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    topic = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Float, nullable=False) # 0 to 1 as accuracy
    difficulty = db.Column(db.Float, nullable=False)
    study_time = db.Column(db.Integer, nullable=False) # minutes
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    percentage = db.Column(db.Float, nullable=False)

class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    model_type = db.Column(db.String(50)) # e.g. 'DKT'
    predicted_score = db.Column(db.Float, nullable=False)
    explanation = db.Column(db.Text, nullable=True) # LLM text
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
