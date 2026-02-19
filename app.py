import os
import threading
import uuid
import time
from flask import Flask, render_template, request, make_response, send_file, jsonify
from werkzeug.utils import secure_filename
from main import process_video

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'output'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB limit

# Store task status in memory (simplest for single user)
tasks = {}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'mp4', 'mov', 'avi'}

def run_processing(task_id, input_path, zundamon_size, audio_balance, video_description="", commentary_interval=0.1, commentator=None, analyst=None, aspect_ratio="16:9", is_preview=False):
    tasks[task_id]['status'] = 'Processing started...'
    
    def status_callback(msg):
        tasks[task_id]['status'] = msg
        print(f"[{task_id}] {msg}")

    try:
        print(f"[{task_id}] Calling process_video (Preview: {is_preview}) for {input_path}")
        output_path = process_video(input_path, status_callback, zundamon_size, audio_balance, video_description, commentary_interval, commentator, analyst, aspect_ratio, is_preview)
        if output_path:
             tasks[task_id]['status'] = 'Done'
             tasks[task_id]['result'] = os.path.basename(output_path)
             tasks[task_id]['output_path'] = output_path
        else:
             tasks[task_id]['status'] = 'Failed'
    except Exception as e:
        tasks[task_id]['status'] = f'Error: {str(e)}'
        print(f"Task {task_id} failed: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Unique filename to avoid collisions
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(save_path)
        
        # Get optional parameters
        zundamon_size = request.form.get('zundamon_size', 1.0)
        audio_balance = request.form.get('audio_balance', 0.3)
        video_description = request.form.get('video_description', "")
        commentary_interval = request.form.get('commentary_interval', 0.1)
        aspect_ratio = request.form.get('aspect_ratio', '16:9')
        is_preview = request.form.get('is_preview', 'false').lower() == 'true'
        
        commentator = request.form.get('commentator', None)
        analyst = request.form.get('analyst', None)
        
        task_id = uuid.uuid4().hex
        tasks[task_id] = {
            'status': 'Queued',
            'filename': filename
        }
        
        # Start processing in background thread
        thread = threading.Thread(target=run_processing, args=(task_id, save_path, zundamon_size, audio_balance, video_description, commentary_interval, commentator, analyst, aspect_ratio, is_preview))
        thread.daemon = True
        thread.start()
        
        return jsonify({'task_id': task_id})
    else:
        return jsonify({'error': 'Invalid file type'}), 400

@app.route('/status/<task_id>')
def status(task_id):
    task = tasks.get(task_id)
    if task:
        return jsonify(task)
    return jsonify({'error': 'Task not found'}), 404

@app.route('/download/<filename>')
def download_file(filename):
    return send_file(os.path.join(app.config['OUTPUT_FOLDER'], filename), as_attachment=True)

@app.route('/assets/<path:filename>')
def serve_assets(filename):
    return send_file(os.path.join('assets', filename))

@app.route('/video/<filename>')
def serve_video(filename):
    return send_file(os.path.join(app.config['OUTPUT_FOLDER'], filename), mimetype='video/mp4')

if __name__ == '__main__':
    # Host 0.0.0.0 allows access from other devices on the network
    port = int(os.environ.get("PORT", 5001))
    app.run(host='0.0.0.0', port=port, debug=True)
