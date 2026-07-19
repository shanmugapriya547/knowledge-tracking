import os
try:
    from google import genai
    from google.genai import types
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

def generate_explanation(student_stats, dkt_predictions):
    """
    Calls Gemini API to generate an explanation and recommendation based on attendance and performance.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not HAS_GENAI or not api_key:
        return _mock_explanation(student_stats, dkt_predictions)
        
    client = genai.Client(api_key=api_key)
    
    prompt = f"""
    You are an AI educational advisor. A student's data has been analyzed by a Deep Knowledge Tracing (DKT) model.
    Based on their statistics, provide an explanation of their weaknesses and recommend a short study plan. Keep it concise.
    Focus on how their attendance corresponds to their performance.
    
    Student Stats:
    - Average Score: {student_stats.get('avg_score', 0):.1f}%
    - Average Attendance: {student_stats.get('avg_attendance', 0):.1f}%
    - Recent Attendance: {student_stats.get('recent_attendance', 0):.1f}%
    - Weakest Skills: {", ".join([s['skill_name'] for s in student_stats.get('weakest_skills', [])])}
    - Score when attendance was High: {student_stats.get('score_when_high_attendance', 'N/A')}
    - Score when attendance was Low: {student_stats.get('score_when_low_attendance', 'N/A')}
    
    DKT Predictive Insights:
    - The DKT model simulation indicates that increasing attendance to 95% would push their pass probability to {dkt_predictions.get('predicted_high_att_prob', 0)*100:.1f}%.
    
    Structure your response:
    1. **Performance Summary**: (1 sentence context)
    2. **Weakness Breakdown**: (What are they missing and how does attendance play a role?)
    3. **Actionable Recommendations**: (2-3 bullet points combining study topics and habit building)
    """
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
    )
    
    return response.text

def _mock_explanation(student_stats, dkt_predictions):
    weak_skills = ", ".join([s['skill_name'] for s in student_stats.get('weakest_skills', [])])
    return f"""
*(Mock Mode - Provide `GEMINI_API_KEY` to use Real GenAI)*

**1. Performance Summary**: 
The student is currently averaging {student_stats.get('avg_score', 0):.1f}%, heavily influenced by their {student_stats.get('avg_attendance', 0):.1f}% attendance rate.

**2. Weakness Breakdown**: 
Struggles are evident in **{weak_skills}**. There is a clear pattern that days marked by lower attendance (average score: {student_stats.get('score_when_low_attendance') or 'N/A'}%) directly limit their ability to absorb complex topics compared to high attendance days ({student_stats.get('score_when_high_attendance') or 'N/A'}%).

**3. Actionable Recommendations**:
- Improve daily attendance: The model predicts a score jump to {dkt_predictions.get('predicted_high_att_prob', 0)*100:.0f}% if attendance hits 95%.
- Review foundational material for *{weak_skills}* using interactive exercises.
- Establish a consistent 30-minute daily review routine to bridge knowledge gaps outside the classroom.
"""
