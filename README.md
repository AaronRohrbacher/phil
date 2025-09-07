# Phil Collins Button Configuration

A web interface for configuring and controlling audio playback via GPIO buttons on a Raspberry Pi.

## Installation
### (Install script coming soon)
### Prerequisites

- Python 3.x
- Flask
- PyDub
- RPi.GPIO (for Raspberry Pi GPIO support)

### Setup

1. Clone this repository or download the files to your Raspberry Pi:

```bash
git clone https://github.com/yourusername/player.git
cd player
```

2. Install required Python packages:

```bash
pip3 install flask pydub RPi.GPIO
```

3. Set up the systemd services for both the player and web interface:

```bash
sudo cp player.service /etc/systemd/system/
sudo cp web.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable player.service
sudo systemctl enable web.service
sudo systemctl start player.service
sudo systemctl start web.service
```

## Usage

### Web Interface

1. Access the web interface by navigating to `http://your-raspberry-pi-ip:5000` in a web browser.

2. The interface allows you to:
   - Upload audio files
   - Select an existing audio file to play
   - Configure start time and duration for playback
   - Set fadeout time in milliseconds
   - Configure the GPIO button pin
   - Test audio playback
   - Save settings and restart the player service

### GPIO Button

Once configured, pressing the button connected to the specified GPIO pin will trigger audio playback according to your settings.

## Systemd Services

### player.service

This service runs the main audio player script that listens for GPIO button presses and plays audio.

```ini
[Unit]
Description=Python Player App
After=network.target sound.target

[Service]
Type=simple
User=phil
WorkingDirectory=/home/phil/player
ExecStart=/home/phil/.pyenv/versions/3.12.11/bin/python /home/phil/player/player.py
Restart=always
RestartSec=5
Environment=PYENV_ROOT=/home/phil/.pyenv
Environment=PATH=/home/phil/.pyenv/versions/3.13.0/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

[Install]
WantedBy=multi-user.target
```

### web.service

This service runs the web interface for configuration.

```ini
[Unit]
Description=Audio Player Web Interface
After=network.target sound.target

[Service]
Type=simple
User=phil
WorkingDirectory=/home/phil/player
ExecStart=/home/phil/.pyenv/versions/3.12.11/bin/python /home/phil/player/web.py
Restart=always
RestartSec=5
Environment=PYENV_ROOT=/home/phil/.pyenv
Environment=PATH=/home/phil/.pyenv/versions/3.13.0/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

[Install]
WantedBy=multi-user.target
```

## Service Management

### Starting Services

```bash
sudo systemctl start player.service
sudo systemctl start web.service
```

### Stopping Services

```bash
sudo systemctl stop player.service
sudo systemctl stop web.service
```

### Checking Service Status

```bash
sudo systemctl status player.service
sudo systemctl status web.service
```

### Viewing Service Logs

```bash
sudo journalctl -u player.service
sudo journalctl -u web.service
```

## File Structure

- `player.py` - Main script for audio playback and GPIO handling
- `web.py` - Web interface for configuration
- `index.html` - HTML template for the web interface
- `style.css` - CSS styles for the web interface
- `app.js` - JavaScript for the web interface
- `player.service` - Systemd service file for the player
- `web.service` - Systemd service file for the web interface

## Troubleshooting

If you encounter issues with the services:

1. Check the service status:
   ```bash
   sudo systemctl status player.service
   sudo systemctl status web.service
   ```

2. View the logs:
   ```bash
   sudo journalctl -u player.service -n 50
   sudo journalctl -u web.service -n 50
   ```

3. Ensure the correct Python version is specified in the service files if you're using a custom Python installation.

4. Verify that all required Python packages are installed.

5. Check file permissions in the project directory.
