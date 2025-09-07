from flask import Flask, render_template_string, request, redirect, flash, jsonify, send_file
import os
import sqlite3
from werkzeug.utils import secure_filename
import tempfile
import json
import numpy as np
from pydub import AudioSegment

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this in production

# Configuration
UPLOAD_FOLDER = '.'  # Root directory
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'ogg', 'm4a', 'flac'}
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Import our database class
try:
    from player import AudioConfig
except ImportError:
    print("Error: player.py not found!")
    print("Make sure you have the player.py file in the same directory.")
    exit(1)

config = AudioConfig()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    settings = config.get_settings()
    
    # Get list of available audio files in root directory (exclude adjusted_audio.wav)
    available_files = []
    for file in os.listdir('.'):
        if allowed_file(file) and file != 'adjusted_audio.wav':
            available_files.append(file)
    
    # Load HTML template from file
    with open('index.html', 'r') as f:
        template = f.read()
    
    return render_template_string(template, settings=settings, available_files=available_files)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('No file selected')
        return redirect('/')
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected')
        return redirect('/')
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join('.', filename)  # Save to root directory
        file.save(filepath)
        
        # Update database to use the new file
        config.update_settings(filename=filename)  # Just the filename, not full path
        flash(f'File {filename} uploaded and set as active!')
    else:
        flash('Invalid file type. Please upload WAV, MP3, OGG, M4A, or FLAC files.')
    
    return redirect('/')

@app.route('/save_settings', methods=['POST'])
def save_settings():
    try:
        # Get all form data
        filename = request.form.get('filename')
        duration = float(request.form.get('duration_seconds', 0))
        start = float(request.form.get('start_seconds', 0))
        fadeout = int(request.form.get('fadeout_time', 3000))
        gpio = int(request.form.get('button_gpio', 21))
        
        # Update settings
        config.update_settings(
            filename=filename,
            duration_seconds=duration,
            start_seconds=start,
            fadeout_time=fadeout,
            button_gpio=gpio
        )
        
        # Restart player.service
        import subprocess
        
        try:
            # Use systemctl to restart the player.service
            subprocess.run(['sudo', 'systemctl', 'restart', 'player.service'], check=True)
            flash('Settings saved and player.service restarted successfully!')
        except subprocess.CalledProcessError as e:
            flash(f'Error restarting player.service: {str(e)}')
        
    except ValueError as e:
        flash(f'Error saving settings: Invalid number format')
    except Exception as e:
        flash(f'Error saving settings: {str(e)}')
    
    return redirect('/')

@app.route('/test_play', methods=['POST'])
def test_play():
    try:
        # Import here to avoid issues if GPIO isn't available
        from player import AudioPlayer
        
        # Create a temporary player instance for testing
        player = AudioPlayer()
        player.play_clip()
        
        return jsonify({'success': True, 'message': 'Playing audio clip'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get_audio_url')
def get_audio_url():
    try:
        settings = config.get_settings()
        if settings and os.path.exists(settings['filename']):
            # Create a relative URL to serve the audio file
            filename = os.path.basename(settings['filename'])
            return jsonify({
                'success': True, 
                'url': f'/serve_audio/{filename}',
                'start': settings['start_seconds'],
                'duration': settings['duration_seconds']
            })
        else:
            return jsonify({'success': False, 'error': 'Audio file not found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/style.css')
def serve_css():
    return send_file('style.css', mimetype='text/css')

@app.route('/app.js')
def serve_js():
    return send_file('app.js', mimetype='application/javascript')

@app.route('/serve_audio/<filename>')
def serve_audio(filename):
    # Serve files from root directory
    filepath = os.path.join('.', filename)
    if os.path.exists(filepath):
        return send_file(filepath)
    
    return "File not found", 404

if __name__ == '__main__':
    print("Starting Audio Player Web Interface...")
    print("Open your browser to: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
