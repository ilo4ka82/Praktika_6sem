from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from werkzeug.utils import secure_filename
import os
from pathlib import Path
from datetime import datetime
import json
import sqlite3
from utils.detector import ElephantDetector
from utils.report_gen import generate_pdf_report, generate_excel_report

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['RESULTS_FOLDER'] = 'results'
app.config['REPORTS_FOLDER'] = 'reports'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'mp4', 'avi', 'mov'}

# Инициализация детектора
detector = ElephantDetector(model_path='models/best.pt')

# Создание необходимых папок
for folder in [app.config['UPLOAD_FOLDER'], app.config['RESULTS_FOLDER'], app.config['REPORTS_FOLDER']]:
    Path(folder).mkdir(parents=True, exist_ok=True)

# Инициализация БД
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS detections
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  filename TEXT,
                  file_type TEXT,
                  elephant_count INTEGER,
                  confidence REAL,
                  timestamp TEXT,
                  result_path TEXT)''')
    conn.commit()
    conn.close()

init_db()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type'}), 400
    
    try:
        # Сохранение файла
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Определение типа файла
        file_ext = filename.rsplit('.', 1)[1].lower()
        file_type = 'image' if file_ext in ['png', 'jpg', 'jpeg'] else 'video'
        
        # Детекция
        if file_type == 'image':
            result = detector.detect_image(filepath)
        else:
            result = detector.detect_video(filepath)
        
        # Сохранение результата в БД
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('''INSERT INTO detections 
                     (filename, file_type, elephant_count, confidence, timestamp, result_path)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (unique_filename, file_type, result['count'], result['avg_confidence'], 
                   datetime.now().isoformat(), result['output_path']))
        conn.commit()
        detection_id = c.lastrowid
        conn.close()
        
        return jsonify({
            'success': True,
            'detection_id': detection_id,
            'count': result['count'],
            'confidence': result['avg_confidence'],
            'result_path': result['output_path'],
            'file_type': file_type
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def get_history():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('SELECT * FROM detections ORDER BY timestamp DESC LIMIT 50')
    rows = c.fetchall()
    conn.close()
    
    history = []
    for row in rows:
        history.append({
            'id': row[0],
            'filename': row[1],
            'file_type': row[2],
            'elephant_count': row[3],
            'confidence': row[4],
            'timestamp': row[5],
            'result_path': row[6]
        })
    
    return jsonify(history)

@app.route('/generate_report/<format>/<int:detection_id>')
def generate_report(format, detection_id):
    try:
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('SELECT * FROM detections WHERE id = ?', (detection_id,))
        detection = c.fetchone()
        conn.close()
        
        if not detection:
            return jsonify({'error': 'Detection not found'}), 404
        
        data = {
            'filename': detection[1],
            'file_type': detection[2],
            'elephant_count': detection[3],
            'confidence': detection[4],
            'timestamp': detection[5],
            'result_path': detection[6]
        }
        
        if format == 'pdf':
            report_path = generate_pdf_report(data, app.config['REPORTS_FOLDER'])
        elif format == 'excel':
            report_path = generate_excel_report(data, app.config['REPORTS_FOLDER'])
        else:
            return jsonify({'error': 'Invalid format'}), 400
        
        return send_file(report_path, as_attachment=True)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/stats')
def get_stats():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Общая статистика с обработкой NULL
    c.execute('SELECT COUNT(*), SUM(elephant_count), AVG(confidence) FROM detections')
    result = c.fetchone()
    
    total_detections = result[0] if result[0] is not None else 0
    total_elephants = result[1] if result[1] is not None else 0
    avg_confidence = result[2] if result[2] is not None else 0.0
    
    # По типам файлов
    c.execute('SELECT file_type, COUNT(*), SUM(elephant_count) FROM detections GROUP BY file_type')
    by_type = c.fetchall()
    
    conn.close()
    
    return jsonify({
        'total_detections': total_detections,
        'total_elephants': total_elephants,
        'avg_confidence': round(avg_confidence, 2) if avg_confidence else 0,
        'by_type': {row[0]: {'count': row[1], 'elephants': row[2] if row[2] else 0} for row in by_type}
    })

# НОВЫЕ РОУТЫ ДЛЯ ОТДАЧИ ФАЙЛОВ
@app.route('/results/<path:filename>')
def serve_result(filename):
    """Отдача файлов результатов"""
    return send_from_directory('results', filename)

@app.route('/static/uploads/<path:filename>')
def serve_upload(filename):
    """Отдача загруженных файлов"""
    return send_from_directory('static/uploads', filename)

if __name__ == '__main__':
    print("🐘 Запуск веб-приложения Elephant Detection")
    print("🌐 Откройте браузер: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)