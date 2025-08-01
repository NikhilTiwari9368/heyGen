import { useState, useEffect } from 'react'
import './App.css'
import { heygenService } from './services/heygenService'

function App() {
  const [isConnected, setIsConnected] = useState(false)
  const [loading, setLoading] = useState(false)
  const [text, setText] = useState('')
  const [videoResult, setVideoResult] = useState(null)
  const [error, setError] = useState('')
  const [accountInfo, setAccountInfo] = useState(null)
  const [checkingCredits, setCheckingCredits] = useState(false)

  // Test API connection on component mount
  useEffect(() => {
    testConnection()
  }, [])

  const testConnection = async () => {
    try {
      setLoading(true)
      const result = await heygenService.testConnection()
      setIsConnected(true)
      console.log('API connected:', result)
    } catch (error) {
      setIsConnected(false)
      setError(`Connection failed: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const checkAccountCredits = async () => {
    try {
      setCheckingCredits(true)
      const result = await heygenService.getAccountInfo()
      setAccountInfo(result)
      console.log('Account info:', result)
      
      if (result.credit_status === 'insufficient') {
        setError('⚠️ Warning: Your Heygen account has insufficient credits. Please add credits before creating videos.')
      }
    } catch (error) {
      setError(`Failed to check account credits: ${error.message}`)
    } finally {
      setCheckingCredits(false)
    }
  }

  const testApiKey = async () => {
    try {
      setLoading(true)
      setError('')
      const result = await heygenService.testApiKey()
      console.log('API Key test result:', result)
      
      if (result.status === 'valid') {
        alert('✅ API Key is valid! You can proceed with video creation.')
      }
    } catch (error) {
      setError(`API Key Test Failed: ${error.message}`)
      console.error('API Key test error:', error)
    } finally {
      setLoading(false)
    }
  }

  const createVideo = async () => {
    if (!text.trim()) {
      setError('Please enter some text')
      return
    }

    try {
      setLoading(true)
      setError('')
      setVideoResult(null)
      
      const videoData = {
        text: text.trim()
      }
      
      console.log('Creating video with text:', text.trim())
      const result = await heygenService.createVideo(videoData)
      setVideoResult(result)
      console.log('Video creation result:', result)
      
      if (result.data?.video_id) {
        alert(`Video created successfully! Video ID: ${result.data.video_id}`)
      }
    } catch (error) {
      const errorMessage = error.message
      setError(errorMessage)
      console.error('Video creation error:', error)
      
      // Show specific alert for billing errors
      if (errorMessage.includes('💳') || errorMessage.includes('Insufficient Credits')) {
        alert('⚠️ Billing Issue: Your Heygen account needs more credits to create videos. Please visit your Heygen dashboard to add credits or upgrade your plan.')
      } else if (errorMessage.includes('🔐') || errorMessage.includes('Authentication')) {
        alert('🔐 Authentication Issue: Your API key appears to be invalid or expired. Please check your API key in the Heygen dashboard.')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="App">
      <header className="App-header">
        <h1>🤖 AI Avatar Video Generator</h1>
        <p>Create AI avatar videos with Heygen API</p>
        
        {/* Connection Status */}
        <div className="connection-status">
          <p>
            Backend Status: 
            <span className={isConnected ? 'connected' : 'disconnected'}>
              {isConnected ? ' ✅ Connected' : ' ❌ Disconnected'}
            </span>
          </p>
          <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', justifyContent: 'center' }}>
            <button onClick={testConnection} disabled={loading}>
              Test Connection
            </button>
            <button onClick={testApiKey} disabled={loading || !isConnected}>
              {loading ? '🔍 Testing API Key...' : '🔐 Test API Key'}
            </button>
            <button onClick={checkAccountCredits} disabled={checkingCredits || !isConnected}>
              {checkingCredits ? '🔄 Checking Credits...' : '💳 Check Credits'}
            </button>
          </div>
          
          {/* Account Info Display */}
          {accountInfo && (
            <div style={{
              marginTop: '10px',
              padding: '10px',
              border: `2px solid ${accountInfo.credit_status === 'sufficient' ? 'green' : 'orange'}`,
              borderRadius: '8px',
              backgroundColor: accountInfo.credit_status === 'sufficient' ? '#e8f5e8' : '#fff3e0'
            }}>
              <p><strong>💰 Account Status:</strong></p>
              <p>Credits: {accountInfo.credit_status === 'sufficient' ? '✅ Sufficient' : '⚠️ Insufficient'}</p>
              {accountInfo.data?.data?.remaining_quota !== undefined && (
                <p>Remaining Quota: {accountInfo.data.data.remaining_quota}</p>
              )}
            </div>
          )}
        </div>

        {/* Error Display */}
        {error && (
          <div className={`error-message ${error.includes('💳') ? 'billing-error' : error.includes('🔐') ? 'auth-error' : ''}`}>
            <p style={{ 
              color: error.includes('💳') ? '#ff6b35' : error.includes('🔐') ? '#d32f2f' : 'red',
              fontWeight: 'bold',
              padding: '10px',
              border: `2px solid ${error.includes('💳') ? '#ff6b35' : error.includes('🔐') ? '#d32f2f' : 'red'}`,
              borderRadius: '8px',
              backgroundColor: error.includes('💳') ? '#fff3e0' : error.includes('🔐') ? '#ffebee' : '#ffe6e6'
            }}>
              {error}
            </p>
            {error.includes('💳') && (
              <div style={{ marginTop: '10px' }}>
                <p><strong>🔗 Quick Solutions:</strong></p>
                <ul style={{ textAlign: 'left', marginLeft: '20px' }}>
                  <li><a href="https://app.heygen.com/billing" target="_blank" rel="noopener noreferrer">Visit Heygen Billing Dashboard</a></li>
                  <li>Add credits to your account</li>
                  <li>Upgrade to a higher plan</li>
                  <li>Check your current credit balance</li>
                </ul>
              </div>
            )}
            {error.includes('🔐') && (
              <div style={{ marginTop: '10px' }}>
                <p><strong>🔧 API Key Solutions:</strong></p>
                <ul style={{ textAlign: 'left', marginLeft: '20px' }}>
                  <li><a href="https://app.heygen.com/settings" target="_blank" rel="noopener noreferrer">Visit Heygen Settings/API</a></li>
                  <li>Generate a new API key</li>
                  <li>Update your .env file with the new key</li>
                  <li>Restart your backend server</li>
                  <li>Verify your account is active</li>
                </ul>
              </div>
            )}
            <button onClick={() => setError('')} style={{ marginTop: '10px' }}>
              Clear Error
            </button>
          </div>
        )}

        {/* Main Video Creation Interface */}
        <div className="main-interface">
          <div className="input-section">
            <h3>✨ Generate Your Avatar Video</h3>
            
            <div className="form-group">
              <label htmlFor="text">💬 Enter text for your avatar to speak:</label>
              <textarea
                id="text"
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Type what you want the AI avatar to say... For example: 'Hello! Welcome to our AI video service. This is amazing technology!'"
                rows={4}
                cols={50}
              />
            </div>

            <button 
              onClick={createVideo} 
              disabled={loading || !text.trim()}
              className="create-video-btn"
            >
              {loading ? '🎬 Creating Video...' : '🚀 Generate Avatar Video'}
            </button>
          </div>

          {/* Results Section */}
          {videoResult && (
            <div className="results-section">
              <h3>✅ Video Creation Result:</h3>
              {videoResult.data?.video_id && (
                <div className="success-info">
                  <p><strong>🎉 Success!</strong></p>
                  <p><strong>Video ID:</strong> {videoResult.data.video_id}</p>
                  {videoResult.data.video_url && (
                    <p><strong>Video URL:</strong> 
                      <a href={videoResult.data.video_url} target="_blank" rel="noopener noreferrer">
                        {videoResult.data.video_url}
                      </a>
                    </p>
                  )}
                </div>
              )}
              <details>
                <summary>📄 Full API Response</summary>
                <pre>{JSON.stringify(videoResult, null, 2)}</pre>
              </details>
            </div>
          )}
        </div>

        {/* Instructions */}
        <div className="instructions">
          <h3>📝 How to use:</h3>
          <ol>
            <li>Make sure the backend is connected (green checkmark above)</li>
            <li>Enter the text you want the AI avatar to speak</li>
            <li>Click "Generate Avatar Video" button</li>
            <li>Wait for the video to be created (this may take a few minutes)</li>
            <li>You'll receive a video ID when it's ready!</li>
          </ol>
        </div>
      </header>
    </div>
  )
}

export default App
