# Heygen API Video Testing Script
# Usage: .\test-heygen-video.ps1

param(
    [string]$Action = "help",
    [string]$VideoId = "",
    [string]$Text = "Hello! This is a test video created with Heygen API."
)

$BaseUrl = "http://localhost:8000/api/heygen"
$Headers = @{
    "Accept" = "application/json"
    "Content-Type" = "application/json"
}

function Write-ColorText {
    param([string]$Text, [string]$Color = "White")
    Write-Host $Text -ForegroundColor $Color
}

function Test-ApiKey {
    Write-ColorText "🔑 Testing API Key..." "Yellow"
    try {
        $response = Invoke-RestMethod -Uri "$BaseUrl/test-api-key/" -Method GET -Headers $Headers
        if ($response.status -eq "valid") {
            Write-ColorText "✅ API Key is valid!" "Green"
            Write-ColorText "Credits available: $($response.data.data.remaining_quota)" "Cyan"
        } else {
            Write-ColorText "❌ API Key is invalid: $($response.message)" "Red"
        }
        return $response
    } catch {
        Write-ColorText "❌ Error testing API key: $($_.Exception.Message)" "Red"
        return $null
    }
}

function Get-AccountInfo {
    Write-ColorText "📊 Getting account information..." "Yellow"
    try {
        $response = Invoke-RestMethod -Uri "$BaseUrl/account/" -Method GET -Headers $Headers
        Write-ColorText "✅ Account Info Retrieved" "Green"
        Write-ColorText "Remaining Credits: $($response.data.data.remaining_quota)" "Cyan"
        Write-ColorText "Credit Status: $($response.credit_status)" "Cyan"
        return $response
    } catch {
        Write-ColorText "❌ Error getting account info: $($_.Exception.Message)" "Red"
        return $null
    }
}

function Create-Video {
    param([string]$VideoText)
    
    Write-ColorText "🎬 Creating video with text: '$VideoText'" "Yellow"
    
    $body = @{
        text = $VideoText
    } | ConvertTo-Json
    
    try {
        $response = Invoke-RestMethod -Uri "$BaseUrl/create-video/" -Method POST -Headers $Headers -Body $body
        
        if ($response.data -and $response.data.video_id) {
            $videoId = $response.data.video_id
            Write-ColorText "✅ Video created successfully!" "Green"
            Write-ColorText "Video ID: $videoId" "Cyan"
            Write-ColorText "Use this command to check status: .\test-heygen-video.ps1 -Action status -VideoId $videoId" "Yellow"
            
            # Save video ID to file for later use
            $videoId | Out-File -FilePath "last_video_id.txt" -Encoding UTF8
            Write-ColorText "Video ID saved to last_video_id.txt" "Gray"
            
            return $videoId
        } else {
            Write-ColorText "❌ Failed to create video: $($response.error)" "Red"
            return $null
        }
    } catch {
        Write-ColorText "❌ Error creating video: $($_.Exception.Message)" "Red"
        return $null
    }
}

function Get-VideoStatus {
    param([string]$VideoId)
    
    if (-not $VideoId) {
        # Try to read from saved file
        if (Test-Path "last_video_id.txt") {
            $VideoId = Get-Content "last_video_id.txt" -Raw
            $VideoId = $VideoId.Trim()
            Write-ColorText "Using saved video ID: $VideoId" "Gray"
        } else {
            Write-ColorText "❌ No video ID provided and no saved video ID found" "Red"
            return $null
        }
    }
    
    Write-ColorText "📊 Checking status for video: $VideoId" "Yellow"
    
    try {
        $response = Invoke-RestMethod -Uri "$BaseUrl/video-status/$VideoId/" -Method GET -Headers $Headers
        
        if ($response.data) {
            $status = $response.data.status
            $duration = $response.data.duration
            $error = $response.data.error
            $videoUrl = $response.data.video_url
            
            Write-ColorText "Status: $status" "Cyan"
            if ($duration) { Write-ColorText "Duration: ${duration}s" "Cyan" }
            if ($error) { Write-ColorText "Error: $error" "Red" }
            
            switch ($status) {
                "completed" {
                    Write-ColorText "🎉 Video is ready!" "Green"
                    if ($videoUrl) {
                        Write-ColorText "Video URL: $videoUrl" "Green"
                        Write-ColorText "Use this command to download: .\test-heygen-video.ps1 -Action download -VideoId $VideoId" "Yellow"
                        
                        # Save video URL to file
                        $videoUrl | Out-File -FilePath "last_video_url.txt" -Encoding UTF8
                        Write-ColorText "Video URL saved to last_video_url.txt" "Gray"
                    }
                }
                "processing" {
                    Write-ColorText "⏳ Video is still processing..." "Yellow"
                    Write-ColorText "Check again in a few moments" "Gray"
                }
                "failed" {
                    Write-ColorText "❌ Video creation failed" "Red"
                }
                default {
                    Write-ColorText "⏳ Status: $status" "Yellow"
                }
            }
            
            return $response
        } else {
            Write-ColorText "❌ Failed to get video status" "Red"
            return $null
        }
    } catch {
        Write-ColorText "❌ Error checking video status: $($_.Exception.Message)" "Red"
        return $null
    }
}

function Start-VideoPolling {
    param([string]$VideoId, [int]$Interval = 10)
    
    if (-not $VideoId) {
        if (Test-Path "last_video_id.txt") {
            $VideoId = (Get-Content "last_video_id.txt" -Raw).Trim()
            Write-ColorText "Using saved video ID: $VideoId" "Gray"
        } else {
            Write-ColorText "❌ No video ID provided" "Red"
            return
        }
    }
    
    Write-ColorText "🔄 Starting polling for video: $VideoId (every ${Interval}s)" "Yellow"
    Write-ColorText "Press Ctrl+C to stop polling" "Gray"
    
    do {
        $response = Get-VideoStatus -VideoId $VideoId
        
        if ($response -and $response.data) {
            $status = $response.data.status
            
            if ($status -eq "completed") {
                Write-ColorText "🎉 Video completed! Stopping polling." "Green"
                break
            } elseif ($status -eq "failed") {
                Write-ColorText "❌ Video failed! Stopping polling." "Red"
                break
            }
        }
        
        Write-ColorText "Waiting ${Interval} seconds before next check..." "Gray"
        Start-Sleep -Seconds $Interval
        
    } while ($true)
}

function Download-Video {
    param([string]$VideoId)
    
    if (-not $VideoId) {
        if (Test-Path "last_video_id.txt") {
            $VideoId = (Get-Content "last_video_id.txt" -Raw).Trim()
        }
    }
    
    # Get video URL
    $response = Get-VideoStatus -VideoId $VideoId
    
    if ($response -and $response.data -and $response.data.video_url) {
        $videoUrl = $response.data.video_url
        $fileName = "heygen_video_${VideoId}.mp4"
        
        Write-ColorText "📥 Downloading video from: $videoUrl" "Yellow"
        Write-ColorText "Saving as: $fileName" "Cyan"
        
        try {
            Invoke-WebRequest -Uri $videoUrl -OutFile $fileName
            Write-ColorText "✅ Video downloaded successfully: $fileName" "Green"
        } catch {
            Write-ColorText "❌ Error downloading video: $($_.Exception.Message)" "Red"
        }
    } else {
        Write-ColorText "❌ Video URL not available. Video may not be ready yet." "Red"
    }
}

function Show-Help {
    Write-ColorText "🎥 Heygen Video Testing Script" "Cyan"
    Write-ColorText "================================" "Cyan"
    Write-ColorText ""
    Write-ColorText "Available commands:" "Yellow"
    Write-ColorText ""
    Write-ColorText "Test API Key:" "White"
    Write-ColorText "  .\test-heygen-video.ps1 -Action test" "Gray"
    Write-ColorText ""
    Write-ColorText "Get Account Info:" "White"
    Write-ColorText "  .\test-heygen-video.ps1 -Action account" "Gray"
    Write-ColorText ""
    Write-ColorText "Create Video:" "White"
    Write-ColorText "  .\test-heygen-video.ps1 -Action create" "Gray"
    Write-ColorText "  .\test-heygen-video.ps1 -Action create -Text \"Your custom text here\"" "Gray"
    Write-ColorText ""
    Write-ColorText "Check Video Status:" "White"
    Write-ColorText "  .\test-heygen-video.ps1 -Action status -VideoId YOUR_VIDEO_ID" "Gray"
    Write-ColorText "  .\test-heygen-video.ps1 -Action status  # Uses saved video ID" "Gray"
    Write-ColorText ""
    Write-ColorText "Poll Video Status (auto-refresh):" "White"
    Write-ColorText "  .\test-heygen-video.ps1 -Action poll -VideoId YOUR_VIDEO_ID" "Gray"
    Write-ColorText "  .\test-heygen-video.ps1 -Action poll  # Uses saved video ID" "Gray"
    Write-ColorText ""
    Write-ColorText "Download Video:" "White"
    Write-ColorText "  .\test-heygen-video.ps1 -Action download -VideoId YOUR_VIDEO_ID" "Gray"
    Write-ColorText "  .\test-heygen-video.ps1 -Action download  # Uses saved video ID" "Gray"
    Write-ColorText ""
    Write-ColorText "Complete Workflow Example:" "Yellow"
    Write-ColorText "  1. .\test-heygen-video.ps1 -Action test" "Gray"
    Write-ColorText "  2. .\test-heygen-video.ps1 -Action create -Text \"Hello World!\"" "Gray"
    Write-ColorText "  3. .\test-heygen-video.ps1 -Action poll" "Gray"
    Write-ColorText "  4. .\test-heygen-video.ps1 -Action download" "Gray"
}

# Main script logic
switch ($Action.ToLower()) {
    "test" { Test-ApiKey }
    "account" { Get-AccountInfo }
    "create" { Create-Video -VideoText $Text }
    "status" { Get-VideoStatus -VideoId $VideoId }
    "poll" { Start-VideoPolling -VideoId $VideoId }
    "download" { Download-Video -VideoId $VideoId }
    "help" { Show-Help }
    default { 
        Write-ColorText "❌ Unknown action: $Action" "Red"
        Show-Help 
    }
}
