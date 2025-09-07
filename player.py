import sqlite3
import os
from gpiozero import Button
from signal import pause
from pydub import AudioSegment
import pygame
import threading
import time

class AudioConfig:
   def __init__(self, db_path="audio_config.db"):
       self.db_path = db_path
       self.init_database()
       
   def init_database(self):
       """Initialize the database with default values"""
       conn = sqlite3.connect(self.db_path)
       cursor = conn.cursor()
       
       cursor.execute("""
           CREATE TABLE IF NOT EXISTS audio_settings (
               id INTEGER PRIMARY KEY,
               filename TEXT NOT NULL,
               duration_seconds REAL NOT NULL,
               start_seconds REAL NOT NULL,
               fadeout_time INTEGER NOT NULL,
               button_gpio INTEGER NOT NULL
           )
       """)
       
       # Check if we have any settings, if not insert defaults
       cursor.execute("SELECT COUNT(*) FROM audio_settings")
       if cursor.fetchone()[0] == 0:
           cursor.execute("""
               INSERT INTO audio_settings (filename, duration_seconds, start_seconds, fadeout_time, button_gpio)
               VALUES (?, ?, ?, ?, ?)
           """, ("in_the_air_tonight.wav", 10.0, 221.158, 3000, 21))
           conn.commit()
       
       conn.close()
   
   def get_settings(self):
       """Get current settings from database"""
       conn = sqlite3.connect(self.db_path)
       cursor = conn.cursor()
       
       cursor.execute("""
           SELECT filename, duration_seconds, start_seconds, fadeout_time, button_gpio 
           FROM audio_settings ORDER BY id DESC LIMIT 1
       """)
       
       result = cursor.fetchone()
       conn.close()
       
       if result:
           return {
               'filename': result[0],
               'duration_seconds': result[1],
               'start_seconds': result[2],
               'fadeout_time': result[3],
               'button_gpio': result[4]
           }
       return None
   
   def update_settings(self, filename=None, duration_seconds=None, start_seconds=None, 
                      fadeout_time=None, button_gpio=None):
       """Update settings in database"""
       current = self.get_settings()
       if not current:
           return False
           
       conn = sqlite3.connect(self.db_path)
       cursor = conn.cursor()
       
       # Update only provided values
       updates = {}
       if filename is not None:
           updates['filename'] = filename
       if duration_seconds is not None:
           updates['duration_seconds'] = duration_seconds
       if start_seconds is not None:
           updates['start_seconds'] = start_seconds
       if fadeout_time is not None:
           updates['fadeout_time'] = fadeout_time
       if button_gpio is not None:
           updates['button_gpio'] = button_gpio
           
       if updates:
           # Insert new record with updated values
           new_settings = current.copy()
           new_settings.update(updates)
           
           cursor.execute("""
               INSERT INTO audio_settings (filename, duration_seconds, start_seconds, fadeout_time, button_gpio)
               VALUES (?, ?, ?, ?, ?)
           """, (new_settings['filename'], new_settings['duration_seconds'], 
                 new_settings['start_seconds'], new_settings['fadeout_time'], 
                 new_settings['button_gpio']))
           
           conn.commit()
       
       conn.close()
       return True

class AudioPlayer:
   def __init__(self):
       self.config = AudioConfig()
       self.settings = self.config.get_settings()
       self.button = None
       self.adjusted_audio_file_path = "adjusted_audio.wav"
       self.setup_audio()
       self.setup_button()
       
   def setup_audio(self):
       """Setup audio processing"""
       if not os.path.exists(self.settings['filename']):
           print(f"Warning: Audio file '{self.settings['filename']}' not found!")
           return
           
       audio = AudioSegment.from_file(self.settings['filename'])
       start_ms = int(self.settings['start_seconds'] * 1000)
       trimmed_audio = audio[start_ms:]
       trimmed_audio.export(self.adjusted_audio_file_path, format="wav")
       
       pygame.mixer.init()
       pygame.mixer.music.load(self.adjusted_audio_file_path)
       
   def setup_button(self):
       """Setup GPIO button"""
       try:
           self.button = Button(self.settings['button_gpio'], pull_up=True, bounce_time=0.05)
           self.button.when_pressed = self.play_clip
       except Exception as e:
           print(f"Warning: Could not setup GPIO button: {e}")
           print("Running without button support")
   
   def play_clip(self):
       """Play the audio clip with fade out"""
       # Ensure mixer is initialized
       if not pygame.mixer.get_init():
           pygame.mixer.init()
           pygame.mixer.music.load(self.adjusted_audio_file_path)
       
       if pygame.mixer.music.get_busy():
           pygame.mixer.music.stop()
       
       print("Playing clip...")
       pygame.mixer.music.play()
       
       def stop_after_delay():
           if self.settings['duration_seconds'] > 0:
               time.sleep(self.settings['duration_seconds'])
               pygame.mixer.music.fadeout(self.settings['fadeout_time'])
               print("Fading out after delay.")
       
       threading.Thread(target=stop_after_delay, daemon=True).start()
   
   def reload_settings(self):
       """Reload settings from database and reconfigure"""
       self.settings = self.config.get_settings()
       self.setup_audio()
       # Note: Button GPIO changes would require restarting the app
   
   def run(self):
       """Run the main application"""
       print("Audio Player Ready!")
       print(f"File: {self.settings['filename']}")
       print(f"Duration: {self.settings['duration_seconds']}s")
       print(f"Start: {self.settings['start_seconds']}s")
       print(f"Fadeout: {self.settings['fadeout_time']}ms")
       
       if self.button:
           print(f"GPIO Button: {self.settings['button_gpio']}")
           print("Press the button to play.")
           pause()
       else:
           print("No button configured. Press Enter to play, 'q' to quit.")
           while True:
               user_input = input().strip().lower()
               if user_input == 'q':
                   break
               self.play_clip()

if __name__ == "__main__":
   player = AudioPlayer()
   player.run()
