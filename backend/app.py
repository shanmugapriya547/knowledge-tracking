from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, User, Performance, Attendance, Prediction
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

# Setup SQLite Database
basedir = os.path.abspath(os.path.dirname(__name__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'student_db.sqlite')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Optional Imports for ML and Analytics
from analytics import analyze_student
from llm_engine import generate_explanation

# We reuse the fallback model logic if PyTorch fails
try:
    import torch
    from model_dkt import DKTModel
    from dataset import StudentDataset
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

def load_dkt_model():
    if not HAS_TORCH or not os.path.exists("dkt_model.pth"):
        return None
    try:
        model_data = torch.load("dkt_model.pth", map_location='cpu')
        model = DKTModel(model_data['num_skills'])
        model.load_state_dict(model_data['model_state_dict'])
        model.eval()
        return model
    except:
        return None

model = load_dkt_model()

def get_student_dataframe(user_id):
    """
    Given a User ID, load their performance history as a Pandas DataFrame
    mirroring the original synthetic format so ML tools work cleanly.
    """
    perf_records = Performance.query.filter_by(student_id=user_id).order_by(Performance.timestamp).all()
    if not perf_records:
        return pd.DataFrame()
        
    # We find the matching attendance percentage per day roughly 
    # For a real app, join the dates. Here we just grab their average or closest attendance.
    att_records = Attendance.query.filter_by(student_id=user_id).all()
    avg_att = sum([a.percentage for a in att_records]) / len(att_records) if att_records else 75.0
    
    # We reconstruct the 'student_df' logic
    data = []
    # To map topic names to ids for the DKT
    # Let's say topic -> id map
    skills_map = {
        "Algebra Basics": 0, "Linear Equations": 1, "Geometry: Angles": 2,  
        "Geometry: Triangles": 3, "Trigonometry": 4, "Calculus: Limits": 5, "Calculus: Derivatives": 6
    }
    
    for p in perf_records:
        data.append({
            'student_id': p.student_id,
            'timestamp': p.timestamp,
            'skill_id': skills_map.get(p.topic, 0),
            'skill_name': p.topic,
            'difficulty': p.difficulty,
            'study_time_mins': p.study_time,
            'attendance_rate': avg_att,
            'correct': int(p.score)
        })
    return pd.DataFrame(data)

def get_population_dataframe():
    """Extract all records for population stats"""
    perf_records = Performance.query.all()
    att_records = Attendance.query.all()
    # Simplified aggregate logic
    return pd.DataFrame({
        'correct': [p.score for p in perf_records],
        'attendance_rate': [a.percentage for a in att_records]
    })

# API Routes
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    user = User.query.filter_by(username=username).first()
    if user and user.password == password:
        return jsonify({
            'success': True, 
            'user': {
                'id': user.id, 'name': user.name, 'role': user.role
            }
        })
    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/api/students', methods=['GET'])
def get_students():
    users = User.query.filter_by(role='student').all()
    return jsonify([{'id': u.id, 'name': u.name, 'username': u.username} for u in users])

@app.route('/api/student/<int:student_id>/dashboard', methods=['GET'])
def student_dashboard(student_id):
    student_df = get_student_dataframe(student_id)
    if student_df.empty:
        return jsonify({'error': 'No data for student'}), 404
        
    pop_df = get_population_dataframe()
    stats = analyze_student(student_df, student_id)
    
    pop_avg_score = pop_df['correct'].mean() * 100 if not pop_df.empty else 0
    pop_avg_att = pop_df['attendance_rate'].mean() if not pop_df.empty else 0

    return jsonify({
        'stats': stats,
        'population': {
            'avg_score': pop_avg_score,
            'avg_attendance': pop_avg_att
        },
        'history': student_df[['timestamp', 'skill_name', 'correct', 'study_time_mins', 'difficulty']].tail(20).to_dict('records')
    })
    
@app.route('/api/student/<int:student_id>/simulate', methods=['POST'])
def simulate(student_id):
    data = request.json
    sim_att = data.get('attendance')
    sim_study = data.get('study_time')
    
    student_df = get_student_dataframe(student_id)
    if student_df.empty:
         return jsonify({'prediction': 0.5})

    # DKT prediction logic
    # Replicates frontend fallback logic from the Streamlit app
    prob = 0.5
    if not HAS_TORCH or model is None:
        recent = student_df.tail(5)
        base_correct = recent['correct'].mean()
        att = sim_att if sim_att is not None else recent['attendance_rate'].mean()
        study = sim_study if sim_study is not None else recent['study_time_mins'].mean()
        
        prob = base_correct * 0.4 + (att / 100.0) * 0.4 + min(study / 60.0, 1.0) * 0.2
        prob = min(max(prob, 0.05), 0.95)
    else:
        dataset = StudentDataset(student_df, max_seq_len=50)
        skill_ids, features, target, mask = dataset[0]
        with torch.no_grad():
            skills = skill_ids.unsqueeze(0)
            feats = features.unsqueeze(0)
            if sim_att is not None or sim_study is not None:
                feats_modified = feats.clone()
                lookback = min(10, len(student_df))
                start_idx = max(0, 50 - lookback)
                if sim_att is not None:
                    feats_modified[0, start_idx:, 1] = sim_att / 100.0
                if sim_study is not None:
                    feats_modified[0, start_idx:, 2] = sim_study / 120.0
                out = model(skills, feats_modified)
                prob = out[0, -1].item()
            else:
                out = model(skills, feats)
                prob = out[0, -1].item()
                
    return jsonify({'prediction': prob, 'model_type': 'DKT' if HAS_TORCH else 'Fallback Regression'})

@app.route('/api/student/<int:student_id>/recommendation', methods=['GET'])
def recommendation(student_id):
    student_df = get_student_dataframe(student_id)
    if student_df.empty:
         return jsonify({'explanation': 'No data available.'})
         
    stats = analyze_student(student_df, student_id)
    dkt_preds = {'base_prediction': 0.5, 'predicted_high_att_prob': 0.85} # Mocked for simplicity
    
    explanation = generate_explanation(stats, dkt_preds)
    return jsonify({'explanation': explanation})

@app.route('/api/student/<int:student_id>/data', methods=['POST'])
def update_data(student_id):
    data = request.json
    try:
        if 'score' in data:
            p = Performance(
                student_id=student_id,
                topic=data.get('topic', 'General'),
                score=float(data.get('score', 0)),
                difficulty=float(data.get('difficulty', 3)),
                study_time=int(data.get('study_time', 30))
            )
            db.session.add(p)
        if 'attendance' in data:
            a = Attendance(
                student_id=student_id,
                date=datetime.utcnow(),
                percentage=float(data.get('attendance'))
            )
            db.session.add(a)
            
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)
