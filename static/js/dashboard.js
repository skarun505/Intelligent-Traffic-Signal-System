/**
 * Intelligent Traffic Signal System - Dashboard JavaScript
 * Real-time updates for traffic stats, signal status, and vehicle counts
 */

// Configuration
const API_BASE = '';
const UPDATE_INTERVAL = 500; // ms

// DOM Elements
const elements = {
    fps: document.getElementById('fps'),
    activeCount: document.getElementById('active-count'),
    totalCount: document.getElementById('total-count'),
    classCounts: document.getElementById('class-counts'),
    trafficScore: document.getElementById('traffic-score'),
    densityBadge: document.getElementById('density-badge'),
    densityBar: document.getElementById('density-bar'),
    signalState: document.getElementById('signal-state'),
    timer: document.getElementById('timer'),
    greenDuration: document.getElementById('green-duration'),
    lightRed: document.getElementById('light-red'),
    lightYellow: document.getElementById('light-yellow'),
    lightGreen: document.getElementById('light-green'),
    lane1: document.getElementById('lane-1'),
    lane2: document.getElementById('lane-2'),
    lane3: document.getElementById('lane-3')
};

// Vehicle class icons
const vehicleIcons = {
    'Bicycle': '🚲',
    'Motorcycle': '🏍️',
    'Scooter': '🛵',
    'Auto-rickshaw': '🛺',
    'Car': '🚗',
    'Van': '🚐',
    'Mini-Truck': '🚚',
    'Bus': '🚌',
    'Truck': '🚛',
    'Tractor': '🚜',
    'Ambulance': '🚑',
    'Fire Truck': '🚒',
    'Police Vehicle': '🚓',
    'Others': '🚙'
};

// Update signal lights
function updateSignalLights(state) {
    // Remove all active states
    elements.lightRed.classList.remove('active');
    elements.lightYellow.classList.remove('active');
    elements.lightGreen.classList.remove('active');

    // Add active class to current state
    if (state === 'RED') {
        elements.lightRed.classList.add('active');
        elements.signalState.className = 'signal-state red';
    } else if (state === 'YELLOW') {
        elements.lightYellow.classList.add('active');
        elements.signalState.className = 'signal-state yellow';
    } else if (state === 'GREEN') {
        elements.lightGreen.classList.add('active');
        elements.signalState.className = 'signal-state green';
    }

    elements.signalState.textContent = state;
}

// Update density display
function updateDensity(score, density) {
    elements.trafficScore.textContent = score.toFixed(1);
    elements.densityBadge.textContent = density;

    // Update badge class
    elements.densityBadge.className = 'density-badge ' + density.toLowerCase();

    // Update progress bar (max score shown is 50)
    const percentage = Math.min((score / 50) * 100, 100);
    elements.densityBar.style.width = percentage + '%';

    // Change bar color based on density
    if (density === 'LOW') {
        elements.densityBar.style.background = 'linear-gradient(90deg, #00ff88, #00d4ff)';
    } else if (density === 'MEDIUM') {
        elements.densityBar.style.background = 'linear-gradient(90deg, #ffd700, #ff9500)';
    } else {
        elements.densityBar.style.background = 'linear-gradient(90deg, #ff4444, #ff0000)';
    }
}

// Update class counts
function updateClassCounts(counts) {
    if (!counts || Object.keys(counts).length === 0) {
        elements.classCounts.innerHTML = '<div class="class-item"><span class="class-name">No vehicles detected</span></div>';
        return;
    }

    let html = '';
    for (const [className, count] of Object.entries(counts)) {
        if (count > 0) {
            const icon = vehicleIcons[className] || '🚙';
            html += `
                <div class="class-item">
                    <span class="class-name">${icon} ${className}</span>
                    <span class="class-count">${count}</span>
                </div>
            `;
        }
    }

    if (html === '') {
        html = '<div class="class-item"><span class="class-name">No vehicles detected</span></div>';
    }

    elements.classCounts.innerHTML = html;
}

// Update lane counts
function updateLaneCounts(laneCounts) {
    elements.lane1.textContent = laneCounts['Lane_1'] || 0;
    elements.lane2.textContent = laneCounts['Lane_2'] || 0;
    elements.lane3.textContent = laneCounts['Lane_3'] || 0;
}

// Fetch and update stats
async function updateStats() {
    try {
        const response = await fetch(API_BASE + '/api/stats');
        if (!response.ok) throw new Error('Failed to fetch stats');

        const stats = await response.json();

        // Update FPS
        elements.fps.textContent = stats.fps || 0;

        // Update counts
        elements.activeCount.textContent = Object.values(stats.class_counts || {}).reduce((a, b) => a + b, 0);
        elements.totalCount.textContent = stats.total_vehicles || 0;

        // Update class counts
        updateClassCounts(stats.class_counts);

        // Update lane counts
        updateLaneCounts(stats.lane_counts || {});

        // Update density
        updateDensity(stats.traffic_score || 0, stats.density || 'LOW');

        // Update signal
        updateSignalLights(stats.signal_state || 'RED');
        elements.timer.textContent = Math.round(stats.time_remaining || 0);
        elements.greenDuration.textContent = stats.green_duration || 20;

    } catch (error) {
        console.error('Error updating stats:', error);
    }
}

// Reset counts
async function resetCounts() {
    try {
        const response = await fetch(API_BASE + '/api/reset');
        if (response.ok) {
            console.log('Counts reset successfully');
            // Update UI immediately
            elements.totalCount.textContent = '0';
            elements.classCounts.innerHTML = '';
            elements.lane1.textContent = '0';
            elements.lane2.textContent = '0';
            elements.lane3.textContent = '0';
        }
    } catch (error) {
        console.error('Error resetting counts:', error);
    }
}

// Handle video upload
async function handleVideoUpload(input) {
    const file = input.files[0];
    if (!file) return;

    const statusDiv = document.getElementById('upload-status');
    statusDiv.className = 'upload-status loading';
    statusDiv.textContent = `📤 Uploading ${file.name}...`;

    const formData = new FormData();
    formData.append('video', file);

    try {
        const response = await fetch(API_BASE + '/api/upload_video', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            statusDiv.className = 'upload-status success';
            statusDiv.textContent = `✅ ${result.message}`;

            // Update mode buttons
            document.getElementById('btn-camera').classList.remove('active');
            document.getElementById('btn-upload').classList.add('active');

            // Reload video feed
            setTimeout(() => {
                document.getElementById('video-feed').src = '/video_feed?' + new Date().getTime();
            }, 1000);
        } else {
            statusDiv.className = 'upload-status error';
            statusDiv.textContent = `❌ ${result.error || 'Upload failed'}`;
        }
    } catch (error) {
        console.error('Upload error:', error);
        statusDiv.className = 'upload-status error';
        statusDiv.textContent = '❌ Upload failed. Please try again.';
    }

    // Clear file input
    input.value = '';
}

// Switch to live camera
async function switchToCamera() {
    const statusDiv = document.getElementById('upload-status');
    statusDiv.className = 'upload-status loading';
    statusDiv.textContent = '📷 Switching to camera...';

    try {
        const response = await fetch(API_BASE + '/api/switch_to_camera', {
            method: 'POST'
        });

        const result = await response.json();

        if (response.ok) {
            statusDiv.className = 'upload-status success';
            statusDiv.textContent = '✅ Live camera active';

            // Update mode buttons
            document.getElementById('btn-camera').classList.add('active');
            document.getElementById('btn-upload').classList.remove('active');

            // Reload video feed
            setTimeout(() => {
                document.getElementById('video-feed').src = '/video_feed?' + new Date().getTime();
                statusDiv.textContent = '';
            }, 1500);
        } else {
            statusDiv.className = 'upload-status error';
            statusDiv.textContent = `❌ ${result.error || 'Failed to switch to camera'}`;
        }
    } catch (error) {
        console.error('Switch error:', error);
        statusDiv.className = 'upload-status error';
        statusDiv.textContent = '❌ Failed to switch. Please try again.';
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚦 Traffic Signal Dashboard initialized');

    // Start periodic updates
    setInterval(updateStats, UPDATE_INTERVAL);

    // Initial update
    updateStats();
});

// Handle video feed errors
document.getElementById('video-feed').addEventListener('error', function () {
    console.error('Video feed error - attempting to reconnect...');
    setTimeout(() => {
        this.src = '/video_feed?' + new Date().getTime();
    }, 2000);
});
