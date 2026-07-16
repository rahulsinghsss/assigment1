import os
import re
from io import BytesIO

from flask import Flask, jsonify, request
from PyPDF2 import PdfReader
from docx import Document

app = Flask(__name__)

SKILL_ALIASES = {
    'react': ['react'],
    'javascript': ['javascript', 'js'],
    'typescript': ['typescript', 'ts'],
    'redux': ['redux'],
    'html': ['html', 'hypertext markup language'],
    'css': ['css', 'cascading style sheets'],
    'python': ['python'],
    'flask': ['flask'],
    'django': ['django'],
    'node.js': ['node.js', 'nodejs', 'node js'],
    'aws': ['aws', 'amazon web services'],
    'docker': ['docker'],
    'kubernetes': ['kubernetes', 'k8s'],
    'sql': ['sql', 'postgresql', 'mysql', 'postgres', 'database'],
    'mongodb': ['mongodb'],
    'git': ['git', 'github', 'gitlab'],
    'java': ['java'],
    'c++': ['c++', 'cpp'],
    'c#': ['c#', 'csharp'],
    'angular': ['angular'],
    'vue': ['vue', 'vue.js'],
    'machine learning': ['machine learning', 'ml'],
    'nlp': ['nlp', 'natural language processing'],
    'pandas': ['pandas'],
    'numpy': ['numpy'],
    'pytorch': ['pytorch'],
    'tensorflow': ['tensorflow'],
    'rest api': ['rest api', 'restful api', 'apis'],
    'graphql': ['graphql'],
    'xxyy': ['xxyy']
}


def normalize(text):
    normalized = text.lower()
    normalized = re.sub(r'[^a-z0-9+#.]+', ' ', normalized)
    return normalized.strip()


def extract_skills(text):
    cleaned = normalize(text)
    skills = set()
    for canonical, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            if re.search(r'\b' + re.escape(alias) + r'\b', cleaned):
                skills.add(canonical)
                break
    return sorted(skills)


def read_resume(file_storage):
    filename = (file_storage.filename or '').lower()
    content = file_storage.read()
    if filename.endswith('.txt'):
        return content.decode('utf-8', errors='ignore')
    if filename.endswith('.pdf'):
        reader = PdfReader(BytesIO(content))
        return '\n'.join(page.extract_text() or '' for page in reader.pages)
    if filename.endswith('.docx'):
        document = Document(BytesIO(content))
        return '\n'.join(paragraph.text for paragraph in document.paragraphs)
    raise ValueError('Unsupported file type. Please upload a .txt, .pdf, or .docx file.')


@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response


@app.route('/', methods=['GET'])
def root():
    return jsonify({'status': 'ok', 'message': 'skill-gap-backend', 'routes': ['/health', '/api/analyze']}), 200


@app.errorhandler(404)
def handle_404(e):
    return jsonify({'error': 'Not found', 'status_code': 404}), 404


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})


@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        resume_file = request.files.get('resume')
        job_description = request.form.get('job_description', '')
        if not resume_file or not job_description:
            return jsonify({'error': 'Resume file and job description are required.'}), 400

        resume_text = read_resume(resume_file)
        resume_skills = extract_skills(resume_text)
        job_skills = extract_skills(job_description)

        matched_skills = sorted(set(resume_skills).intersection(job_skills))
        missing_skills = sorted(set(job_skills).difference(resume_skills))
        total = max(len(job_skills), 1)
        match_percentage = round((len(matched_skills) / total) * 100) if total else 0

        return jsonify({
            'resume_skills': resume_skills,
            'job_skills': job_skills,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'match_percentage': match_percentage
        })
    except Exception as exc:
        return jsonify({'error': str(exc)}), 400


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5001'))
    app.run(debug=True, host='0.0.0.0', port=port)
