import os
import random
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory # type: ignore
from flask_cors import CORS # type: ignore
from dotenv import load_dotenv # type: ignore
from openai import OpenAI # type: ignore

load_dotenv()

client = OpenAI(
    api_key=os.getenv("MEGALLM_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://ai.megallm.io/v1")
)

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

# --- REAL-TIME UTILS ---
def get_market_delta(skill_name: str) -> float:
    """Simulates a 'real-time' market trend for a skill."""
    random.seed(skill_name + str(datetime.now().day))
    val = random.uniform(-5.0, 5.0)
    # Using format string to avoid linter confusion with round()
    return float("{:.2f}".format(val))

# --- MOCK PERSISTENT DATA ---
user_assessments = {}
users = {
    "test@example.com": {
        "firstName": "Sanchit", 
        "lastName": "Singla", 
        "email": "test@example.com", 
        "role": "Software Engineer", 
        "password": "password123"
    }
}

# Pre-populate demo user data to make it 'workable' immediately
user_assessments["test@example.com"] = {
    "skills": [
        {"name": "Python", "badge": "blue"},
        {"name": "Machine Learning", "badge": "teal"},
        {"name": "React", "badge": "amber"},
        {"name": "System Architecture", "badge": "blue"}
    ],
    "entropy": [
        {"skill": "Python", "score": 85, "status": "Stable"},
        {"skill": "Generative AI", "score": 92, "status": "Stable"},
        {"skill": "Legacy PHP", "score": 35, "status": "At Risk"},
        {"skill": "React", "score": 75, "status": "Monitor"}
    ],
    "careerScore": 82,
    "entropyLevel": "Low",
    "careers": [
        {"icon": "🤖", "title": "AI Solutions Architect", "desc": "Design and implement AI-driven infrastructure.", "tag": "Trending", "tagStyle": "background:rgba(20,184,166,0.1);color:#14B8A6;"},
        {"icon": "🛡️", "title": "Security Lead", "desc": "Protecting systems from adversarial AI attacks.", "tag": "Critical", "tagStyle": "background:rgba(239,68,68,0.1);color:#EF4444;"}
    ],
    "scholarships": [
        {"name": "Google AI Research Grant", "tags": [{"label": "Merit", "style": "background:#14B8A6;"}], "applyUrl": "#"}
    ],
    "counselors": [
        {"name": "Dr. Sarah Mitchell", "initials": "SM", "title": "AI Ethics Consultant", "exp": "12y Exp", "bearing": 45, "distKm": 2.1}
    ]
}

# --- STATIC CONTENT ROUTES ---

@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, 'index.html')

# --- API ROUTES ---

@app.route('/api/signin', methods=['POST'])
def signin():
    data = request.json or {}
    email = str(data.get('email', 'guest'))
    password = data.get('password')
    
    user = users.get(email)
    if user and user['password'] == password:
        assessment = user_assessments.get(email, {})
        return jsonify({
            "user": user,
            "assessment": assessment
        }), 200
    return jsonify({"error": "Invalid email or password"}), 401

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json or {}
    email = data.get('email')
    if not email:
        return jsonify({"error": "Email is required"}), 400
    if email in users:
        return jsonify({"error": "Account already exists"}), 400
    users[email] = data
    return jsonify({"user": data}), 201

@app.route('/api/parse-skills', methods=['POST'])
def parse_skills():
    data = request.json or {}
    history = data.get('history', '')
    provided_skills_str = data.get('skills', '')
    provided_skills = provided_skills_str.split(',') if isinstance(provided_skills_str, str) else []
    email = data.get('email', 'guest')
    
    keywords = ["Python", "JavaScript", "React", "Flask", "AI", "Machine Learning", "Data Analysis", "Project Management", "Design", "SQL", "Cloud Computing", "DevOps"]
    extracted = [k for k in keywords if k.lower() in str(history).lower()]
    
    all_skills = list(set([s.strip() for s in provided_skills if s.strip()] + extracted))
    if not all_skills:
        all_skills = ["Analytical Thinking", "Communication", "Problem Solving"]
        
    badges = ['blue', 'teal', 'amber']
    formatted_skills = [{"name": s, "badge": badges[i % 3]} for i, s in enumerate(all_skills)]
    
    if email != 'guest':
        if email not in user_assessments: user_assessments[email] = {}
        user_assessments[email]['skills'] = formatted_skills
    
    return jsonify({"skills": formatted_skills}), 200

@app.route('/api/entropy-analysis', methods=['POST'])
def entropy_analysis():
    data = request.json or {}
    profile = data.get('profile', {})
    skills_str = str(profile.get('skills', ''))
    email = str(profile.get('email', 'guest'))
    
    skills = [s.strip() for s in str(skills_str).split(',') if s.strip()]
    if not skills:
        skills = ["Digital Literacy", "Collaboration", "Strategic Planning"]

    entropy = []
    total_score = 0
    statuses = ['Stable', 'Monitor', 'At Risk']
    
    for s in skills:
        score = 80 + int(get_market_delta(s)) 
        score = max(20, min(98, score))
        status = statuses[0] if score > 75 else statuses[1] if score > 45 else statuses[2]
        entropy.append({"skill": s, "score": score, "status": status})
        total_score += score
    
    career_score = int(total_score / len(entropy))
    entropy_level = 'Low' if career_score > 75 else 'Med' if career_score > 40 else 'High'
    
    if email != 'guest':
        if email not in user_assessments: user_assessments[email] = {}
        user_assessments[email]['entropy'] = entropy
        user_assessments[email]['careerScore'] = career_score
        user_assessments[email]['entropyLevel'] = entropy_level
    
    return jsonify({
        "entropy": entropy,
        "careerScore": career_score,
        "entropyLevel": entropy_level,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }), 200

@app.route('/api/career-recommend', methods=['POST'])
def career_recommend():
    data = request.json or {}
    profile = data.get('profile', {})
    email = profile.get('email', 'guest')
    
    time_seed = datetime.now().hour
    options = [
        {"icon": "🤖", "title": "AI Solutions Architect", "desc": "Design and implement AI-driven infrastructure.", "tag": "High Demand", "tagStyle": "background:rgba(20,184,166,0.1);color:#14B8A6;"},
        {"icon": "🛡️", "title": "Cybersecurity Engineer", "desc": "Protecting systems from predictive AI threats.", "tag": "Critical", "tagStyle": "background:rgba(239,68,68,0.1);color:#EF4444;"},
        {"icon": "📊", "title": "Data Strategist", "desc": "Using predictive analytics for business growth.", "tag": "Emerging", "tagStyle": "background:rgba(37,99,235,0.1);color:#2563EB;"},
        {"icon": "🧬", "title": "Bioinformatics Analyst", "desc": "Analyzing biological data with machine learning.", "tag": "Future Move", "tagStyle": "background:rgba(139,92,246,0.1);color:#8B5CF6;"}
    ]
    random.seed(time_seed)
    careers = random.sample(options, 3)
    
    if email != 'guest':
        if email not in user_assessments: user_assessments[email] = {}
        user_assessments[email]['careers'] = careers
        
    return jsonify({"careers": careers}), 200

@app.route('/api/scholarship-match', methods=['POST'])
def scholarship_match():
    data = request.json or {}
    profile = data.get('profile', {})
    email = profile.get('email', 'guest')
    
    scholarships = [
        {"name": "Global Tech Innovation Grant", "tags": [{"label": f"Merit-{datetime.now().year}", "style": "background:#14B8A6;"}], "applyUrl": "#"},
        {"name": "Inclusive Future Scholarship", "tags": [{"label": "Financial Aid", "style": "background:#F59E0B;"}], "applyUrl": "#"}
    ]
    
    if email != 'guest':
        if email not in user_assessments: user_assessments[email] = {}
        user_assessments[email]['scholarships'] = scholarships
        
    return jsonify({"scholarships": scholarships}), 200

@app.route('/api/counselor-match', methods=['POST'])
def counselor_match():
    data = request.json or {}
    email = data.get('email', 'guest')
    
    counselors = [
        {"name": "Dr. Sarah Mitchell", "initials": "SM", "title": "AI Ethics Consultant", "exp": "12y Exp", "bearing": 45, "distKm": 2.1},
        {"name": "Dr. Aris Thorne", "initials": "AT", "title": "Career Architect", "exp": "14y Exp", "bearing": 45, "distKm": float("{:.2f}".format(1.2 + random.uniform(0.1, 0.5)))},
        {"name": "Elena Vance", "initials": "EV", "title": "Digital Transformation", "exp": "8y Exp", "bearing": 130, "distKm": float("{:.2f}".format(4.5 + random.uniform(0.1, 0.5)))},
        {"name": "Marcus Wright", "initials": "MW", "title": "Inclusive Industry Lead", "exp": "11y Exp", "bearing": 210, "distKm": float("{:.2f}".format(3.1 + random.uniform(0.1, 0.5)))}
    ]
    
    if email != 'guest':
        if email not in user_assessments: user_assessments[email] = {}
        user_assessments[email]['counselors'] = counselors
        
    return jsonify({"counselors": counselors}), 200

@app.route('/api/chat', methods=['POST'])
def chat():
    data    = request.json or {}
    message = data.get('message', '')
    email   = data.get('email', 'guest')
    
    # Get user context if available
    user = users.get(email, {})
    assessment = user_assessments.get(email, {})
    first_name = user.get('firstName', 'there')
    role = user.get('role', 'professional')
    
    # Safely extract skills
    raw_skills = assessment.get('skills', [])
    skills_list = []
    if isinstance(raw_skills, list):
        for s in raw_skills:
            if isinstance(s, dict) and 'name' in s:
                skills_list.append(s['name'])
            elif isinstance(s, str):
                skills_list.append(s)
    
    context_prompt = f"User: {first_name}, Role: {role}, Skills: {', '.join(skills_list) if skills_list else 'Not set'}. "
    context_prompt += f"Career Score: {assessment.get('careerScore', 'N/A')}, Entropy Level: {assessment.get('entropyLevel', 'N/A')}."

    persona = (
        "You are an inclusive, evidence-informed career counsellor chatbot. "
        "Your tone: Professional, warm, respectful, encouraging, and non-judgmental. "
        "Style: Clear, concise language. Avoid jargon. Normalize uncertainty. "
        "Interaction Model: "
        "1. Gradually gather info (education, skills, interests, constraints, accessibility). "
        "2. IMPORTANT: You MUST ask about family income or college budget BEFORE suggesting any career paths. "
        "3. Adapt communication for disabilities/neurodivergence (simplified language, structured steps). "
        "4. Suggestions: 3-5 personalized options. Each must include: Overview, Rationale, Daily tasks, Competencies, Entry paths, Time to entry, Cost (Free/Low/Med/High), and one Actionable step. "
        "Constraints: No big paragraphs. No unnecessary details. No medical/legal advice. Neutral on parental pressure. Provide script for family dialogue if needed. Encourage professional help if safety risk emerges. "
        f"Context: {context_prompt}."
    )

    def generate():
        try:
            stream = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": persona},
                    {"role": "user", "content": message}
                ],
                max_tokens=800,
                stream=True
            )
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            print(f"MegaLLM Error: {e}")
            yield f"I'm operating in simplified mode. How can I help you today? (Note: {str(e)})"

    return app.response_class(generate(), mimetype='text/plain')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
