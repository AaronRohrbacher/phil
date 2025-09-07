let wavesurfer;
let currentRegion;
let isLoaded = false;

function initWavesurfer() {
    if (wavesurfer) {
        wavesurfer.destroy();
    }
    
    wavesurfer = WaveSurfer.create({
        container: '#waveform',
        waveColor: '#007bff',
        progressColor: '#0056b3',
        cursorColor: '#dc3545',
        barWidth: 2,
        barRadius: 3,
        responsive: true,
        height: 128,
        normalize: true,
        plugins: [
            WaveSurfer.regions.create({
                regions: []
            })
        ]
    });
    
    // Handle region updates
    wavesurfer.on('region-update-end', function(region) {
        const duration = region.end - region.start;
        updateTimeInputs(region.start, duration);
        updateFormInputs(region.start, duration);
    });
}

function loadWaveform() {
    if (!wavesurfer) {
        initWavesurfer();
    }
    
    fetch('/get_audio_url')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                wavesurfer.load(data.url);
                
                wavesurfer.on('ready', function() {
                    isLoaded = true;
                    createInitialRegion();
                });
                
                wavesurfer.on('error', function(error) {
                    console.error('Wavesurfer error:', error);
                    alert('Error loading waveform.');
                });
            } else {
                alert('Error loading audio: ' + data.error);
            }
        })
        .catch(error => {
            console.error('Fetch error:', error);
            alert('Error loading waveform: ' + error);
        });
}

function createInitialRegion() {
    const startTime = parseFloat(document.getElementById('startTime').value);
    const duration = parseFloat(document.getElementById('duration').value);
    const totalDuration = wavesurfer.getDuration();
    
    wavesurfer.clearRegions();
    
    const validStart = Math.max(0, Math.min(startTime, totalDuration));
    const validEnd = Math.min(validStart + duration, totalDuration);
    const validDuration = validEnd - validStart;
    
    currentRegion = wavesurfer.addRegion({
        start: validStart,
        end: validEnd,
        color: 'rgba(0, 123, 255, 0.3)',
        drag: true,
        resize: true
    });
    
    updateTimeInputs(validStart, validDuration);
    updateFormInputs(validStart, validDuration);
}

function updateRegion() {
    if (!isLoaded || !wavesurfer) return;
    
    const startTime = parseFloat(document.getElementById('startTime').value) || 0;
    const duration = parseFloat(document.getElementById('duration').value) || 0.1;
    const totalDuration = wavesurfer.getDuration();
    
    const validStart = Math.max(0, Math.min(startTime, totalDuration - 0.1));
    const validEnd = Math.min(validStart + duration, totalDuration);
    const validDuration = validEnd - validStart;
    
    if (currentRegion) {
        currentRegion.update({
            start: validStart,
            end: validEnd
        });
    }
    
    updateTimeInputs(validStart, validDuration);
    updateFormInputs(validStart, validDuration);
}

function updateTimeInputs(start, duration) {
    const end = start + duration;
    
    document.getElementById('startTime').value = start.toFixed(3);
    document.getElementById('duration').value = duration.toFixed(3);
    
    document.getElementById('selectionInfo').textContent = 
        `${start.toFixed(3)}s - ${end.toFixed(3)}s (${duration.toFixed(3)}s duration)`;
}

function updateFormInputs(start, duration) {
    document.getElementById('start_seconds').value = start.toFixed(3);
    document.getElementById('duration_seconds').value = duration.toFixed(3);
}

function playRegion() {
    if (currentRegion && wavesurfer) {
        currentRegion.play();
    } else {
        alert('Please load the waveform first');
    }
}

function stopPlayback() {
    if (wavesurfer) {
        wavesurfer.stop();
    }
}

function testPlay() {
    const button = event.target;
    const originalText = button.textContent;
    button.textContent = 'Playing...';
    button.disabled = true;
    
    fetch('/test_play', {method: 'POST'})
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                setTimeout(() => {
                    button.textContent = originalText;
                    button.disabled = false;
                }, 2000);
            } else {
                alert('Error: ' + data.error);
                button.textContent = originalText;
                button.disabled = false;
            }
        })
        .catch(error => {
            alert('Error playing audio: ' + error);
            button.textContent = originalText;
            button.disabled = false;
        });
}

document.addEventListener('DOMContentLoaded', function() {
    initWavesurfer();
    loadWaveform(); // Auto-load waveform on page load
});
