from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def dashboard_view(request):
    """Serve the video testing dashboard"""
    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Heygen Video Testing Dashboard</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            line-height: 1.6;
        }
        .container {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }
        .panel {
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border: 1px solid #dee2e6;
        }
        .full-width {
            grid-column: 1 / -1;
        }
        button {
            background-color: #007bff;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            margin: 5px;
        }
        button:hover {
            background-color: #0056b3;
        }
        button:disabled {
            background-color: #6c757d;
            cursor: not-allowed;
        }
        input, textarea {
            width: 100%;
            padding: 8px;
            margin: 5px 0;
            border: 1px solid #ccc;
            border-radius: 4px;
            box-sizing: border-box;
        }
        textarea {
            height: 100px;
            resize: vertical;
        }
        .status {
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
            border: 1px solid;
        }
        .success {
            background-color: #d4edda;
            border-color: #c3e6cb;
            color: #155724;
        }
        .error {
            background-color: #f8d7da;
            border-color: #f5c6cb;
            color: #721c24;
        }
        .info {
            background-color: #cce5ff;
            border-color: #99ccff;
            color: #004085;
        }
        .warning {
            background-color: #fff3cd;
            border-color: #ffeaa7;
            color: #856404;
        }
        .video-container {
            margin: 20px 0;
        }
        video {
            width: 100%;
            max-width: 640px;
            height: auto;
            border: 1px solid #ccc;
            border-radius: 8px;
        }
        .json-display {
            background-color: #f1f1f1;
            padding: 15px;
            border-radius: 5px;
            font-family: monospace;
            white-space: pre-wrap;
            max-height: 300px;
            overflow-y: auto;
        }
        .step-by-step {
            background-color: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .polling {
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }
        .video-info {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin: 10px 0;
        }
        .video-info div {
            padding: 8px;
            background-color: #f8f9fa;
            border-radius: 4px;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <h1>🎥 Heygen Video Testing Dashboard</h1>
    
    <div class="step-by-step">
        <h3>📋 How to Test Video Creation & URLs:</h3>
        <ol>
            <li><strong>Create Video:</strong> Enter text and click "Create Video"</li>
            <li><strong>Get Video ID:</strong> Copy the video_id from the response</li>
            <li><strong>Check Status:</strong> Use the video ID to check processing status</li>
            <li><strong>Get Video URL:</strong> When status is "completed", you'll get the download URL</li>
        </ol>
    </div>

    <div class="container">
        <!-- Video Creation Panel -->
        <div class="panel">
            <h2>🎬 Create Video</h2>
            <textarea id="videoText" placeholder="Enter the text for your avatar to speak...">Hello! This is a test video created with Heygen API.</textarea>
            <button onclick="createVideo()">Create Video</button>
            <div id="createStatus"></div>
            <div id="videoIdDisplay"></div>
        </div>

        <!-- Video Status Check Panel -->
        <div class="panel">
            <h2>📊 Check Video Status</h2>
            <input type="text" id="videoIdInput" placeholder="Enter video ID to check status">
            <button onclick="checkVideoStatus()">Check Status</button>
            <button onclick="startPolling()" id="pollButton">Start Auto-Polling</button>
            <button onclick="stopPolling()" id="stopPollButton" disabled>Stop Polling</button>
            <div id="statusDisplay"></div>
        </div>

        <!-- Video Player Panel -->
        <div class="panel full-width">
            <h2>🎞️ Video Player</h2>
            <div id="videoPlayerContainer">
                <p>Video will appear here once it's ready...</p>
            </div>
            <div id="videoInfo"></div>
        </div>

        <!-- API Response Panel -->
        <div class="panel full-width">
            <h2>📋 API Responses</h2>
            <div id="apiResponses" class="json-display">API responses will appear here...</div>
        </div>
    </div>

    <!-- Quick Test Buttons -->
    <div class="panel" style="margin-top: 20px;">
        <h2>🚀 Quick Tests</h2>
        <button onclick="testApiKey()">Test API Key</button>
        <button onclick="getAccount()">Get Account Info</button>
        <button onclick="getAvatars()">Get Available Avatars</button>
        <button onclick="getVoices()">Get Available Voices</button>
    </div>

    <script>
        let pollingInterval = null;
        const API_BASE = '/api/heygen'; // Use relative URL since we're serving from Django

        function displayStatus(elementId, message, type = 'info') {
            const element = document.getElementById(elementId);
            element.innerHTML = `<div class="status ${type}">${message}</div>`;
        }

        function displayResponse(data) {
            const element = document.getElementById('apiResponses');
            const timestamp = new Date().toLocaleTimeString();
            element.textContent = `[${timestamp}] \\n${JSON.stringify(data, null, 2)}\\n\\n` + element.textContent;
        }

        async function createVideo() {
            const text = document.getElementById('videoText').value;
            if (!text.trim()) {
                displayStatus('createStatus', 'Please enter some text', 'error');
                return;
            }

            displayStatus('createStatus', 'Creating video... Please wait.', 'info');
            
            try {
                const response = await fetch(`${API_BASE}/create-video/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify({ text: text })
                });

                const data = await response.json();
                displayResponse(data);

                if (response.ok && data.data && data.data.video_id) {
                    const videoId = data.data.video_id;
                    displayStatus('createStatus', `Video created successfully! Video ID: ${videoId}`, 'success');
                    document.getElementById('videoIdDisplay').innerHTML = `
                        <div class="status success">
                            <strong>Video ID:</strong> ${videoId}
                            <button onclick="copyToClipboard('${videoId}')">Copy ID</button>
                            <button onclick="document.getElementById('videoIdInput').value='${videoId}'">Use for Status Check</button>
                        </div>
                    `;
                    
                    // Auto-start checking status
                    document.getElementById('videoIdInput').value = videoId;
                    setTimeout(() => startPolling(), 2000);
                } else {
                    displayStatus('createStatus', `Error: ${data.error || 'Failed to create video'}`, 'error');
                }
            } catch (error) {
                displayStatus('createStatus', `Network error: ${error.message}`, 'error');
                displayResponse({ error: error.message });
            }
        }

        async function checkVideoStatus(showLoading = true) {
            const videoId = document.getElementById('videoIdInput').value;
            if (!videoId) {
                displayStatus('statusDisplay', 'Please enter a video ID', 'error');
                return;
            }

            if (showLoading) {
                displayStatus('statusDisplay', 'Checking video status...', 'info');
            }

            try {
                const response = await fetch(`${API_BASE}/video-status/${videoId}/`);
                const data = await response.json();
                
                if (!showLoading) {
                    // Don't spam the response log during polling
                } else {
                    displayResponse(data);
                }

                if (response.ok && data.data) {
                    const status = data.data.status;
                    const statusClass = status === 'completed' ? 'success' : 
                                      status === 'failed' ? 'error' : 'info';
                    
                    let statusMessage = `Status: ${status}`;
                    
                    if (data.data.duration) {
                        statusMessage += ` | Duration: ${data.data.duration}s`;
                    }
                    
                    displayStatus('statusDisplay', statusMessage, statusClass);

                    // Display video info
                    const videoInfoHtml = `
                        <div class="video-info">
                            <div><strong>Status:</strong> ${status}</div>
                            <div><strong>Video ID:</strong> ${videoId}</div>
                            <div><strong>Duration:</strong> ${data.data.duration || 'N/A'}s</div>
                            <div><strong>Error:</strong> ${data.data.error || 'None'}</div>
                        </div>
                    `;
                    document.getElementById('videoInfo').innerHTML = videoInfoHtml;

                    if (status === 'completed' && data.data.video_url) {
                        displayVideo(data.data.video_url, data.data);
                        if (pollingInterval) {
                            stopPolling();
                            displayStatus('statusDisplay', 'Video completed! Polling stopped.', 'success');
                        }
                    } else if (status === 'failed') {
                        if (pollingInterval) {
                            stopPolling();
                            displayStatus('statusDisplay', `Video failed: ${data.data.error || 'Unknown error'}`, 'error');
                        }
                    }
                } else {
                    displayStatus('statusDisplay', `Error: ${data.error || 'Failed to get status'}`, 'error');
                }
            } catch (error) {
                displayStatus('statusDisplay', `Network error: ${error.message}`, 'error');
                if (showLoading) displayResponse({ error: error.message });
            }
        }

        function displayVideo(videoUrl, videoData) {
            const container = document.getElementById('videoPlayerContainer');
            container.innerHTML = `
                <video controls>
                    <source src="${videoUrl}" type="video/mp4">
                    Your browser does not support the video tag.
                </video>
                <div style="margin-top: 10px;">
                    <strong>Video URL:</strong> 
                    <a href="${videoUrl}" target="_blank">${videoUrl}</a>
                    <button onclick="copyToClipboard('${videoUrl}')">Copy URL</button>
                    <button onclick="downloadVideo('${videoUrl}', '${videoData.video_id || 'video'}')">Download</button>
                </div>
            `;
        }

        function startPolling() {
            if (pollingInterval) stopPolling();
            
            const videoId = document.getElementById('videoIdInput').value;
            if (!videoId) {
                displayStatus('statusDisplay', 'Please enter a video ID first', 'error');
                return;
            }

            pollingInterval = setInterval(() => {
                checkVideoStatus(false);
            }, 5000); // Check every 5 seconds

            document.getElementById('pollButton').disabled = true;
            document.getElementById('stopPollButton').disabled = false;
            document.getElementById('statusDisplay').classList.add('polling');
            displayStatus('statusDisplay', 'Auto-polling started... Checking every 5 seconds', 'info');
        }

        function stopPolling() {
            if (pollingInterval) {
                clearInterval(pollingInterval);
                pollingInterval = null;
            }
            document.getElementById('pollButton').disabled = false;
            document.getElementById('stopPollButton').disabled = true;
            document.getElementById('statusDisplay').classList.remove('polling');
        }

        async function testApiKey() {
            try {
                const response = await fetch(`${API_BASE}/test-api-key/`);
                const data = await response.json();
                displayResponse(data);
                
                const status = data.status === 'valid' ? 'success' : 'error';
                displayStatus('createStatus', `API Key: ${data.message}`, status);
            } catch (error) {
                displayResponse({ error: error.message });
            }
        }

        async function getAccount() {
            try {
                const response = await fetch(`${API_BASE}/account/`);
                const data = await response.json();
                displayResponse(data);
            } catch (error) {
                displayResponse({ error: error.message });
            }
        }

        async function getAvatars() {
            try {
                const response = await fetch(`${API_BASE}/avatars/`);
                const data = await response.json();
                displayResponse(data);
            } catch (error) {
                displayResponse({ error: error.message });
            }
        }

        async function getVoices() {
            try {
                const response = await fetch(`${API_BASE}/voices/`);
                const data = await response.json();
                displayResponse(data);
            } catch (error) {
                displayResponse({ error: error.message });
            }
        }

        function copyToClipboard(text) {
            navigator.clipboard.writeText(text).then(() => {
                alert('Copied to clipboard!');
            });
        }

        function downloadVideo(url, filename) {
            const a = document.createElement('a');
            a.href = url;
            a.download = `${filename}.mp4`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
        }

        function getCookie(name) {
            let cookieValue = null;
            if (document.cookie && document.cookie !== '') {
                const cookies = document.cookie.split(';');
                for (let i = 0; i < cookies.length; i++) {
                    const cookie = cookies[i].trim();
                    if (cookie.substring(0, name.length + 1) === (name + '=')) {
                        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                        break;
                    }
                }
            }
            return cookieValue;
        }

        // Auto-test API key on page load
        window.addEventListener('DOMContentLoaded', () => {
            testApiKey();
        });
    </script>
</body>
</html>'''
    return HttpResponse(html_content)
