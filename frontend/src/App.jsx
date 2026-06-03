import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [repoUrl, setRepoUrl] = useState('');
  const [branch, setBranch] = useState('main');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const apiBase = import.meta.env.VITE_API_URL || '/api';
      const response = await axios.post(
        `${apiBase}/generate`,
        {
          repo_url: repoUrl,
          branch: branch,
        }
      );

      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const downloadDockerfile = () => {
    if (!result?.dockerfile_content) return;

    const element = document.createElement('a');
    const file = new Blob([result.dockerfile_content], { type: 'text/plain' });
    element.href = URL.createObjectURL(file);
    element.download = 'Dockerfile';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  const copyToClipboard = () => {
    if (!result?.dockerfile_content) return;
    navigator.clipboard.writeText(result.dockerfile_content);
    alert('Dockerfile copied to clipboard!');
  };

  return (
    <div className="app">
      <header className="header">
        <h1>🐳 DockerForge</h1>
        <p>AI-Powered Dockerfile Generator</p>
      </header>

      <main className="container">
        <form onSubmit={handleSubmit} className="form">
          <div className="form-group">
            <label htmlFor="repoUrl">GitHub Repository URL *</label>
            <input
              id="repoUrl"
              type="text"
              placeholder="https://github.com/user/repo"
              value={repoUrl}
              onChange={(e) => setRepoUrl(e.target.value)}
              required
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="branch">Branch</label>
            <input
              id="branch"
              type="text"
              placeholder="main"
              value={branch}
              onChange={(e) => setBranch(e.target.value)}
              disabled={loading}
            />
          </div>

          <button type="submit" disabled={loading} className="submit-btn">
            {loading ? 'Generating Dockerfile...' : 'Generate Dockerfile'}
          </button>
        </form>

        {error && (
          <div className="error-box">
            <h3>❌ Error</h3>
            <p>{error}</p>
          </div>
        )}

        {result && (
          <div className="result-box">
            <div className="result-header">
              <h2>✅ {result.status === 'success' ? 'Success!' : 'Generation Complete'}</h2>
              <div className="result-meta">
                <span>Retries: {result.retry_count}</span>
                <span>Time: {result.generation_time?.toFixed(2)}s</span>
                <span>Container Verified: {result.container_verified ? '✓' : '✗'}</span>
              </div>
            </div>

            {result.error_message && (
              <div className="warning-box">
                <h4>⚠️ Error During Generation</h4>
                <pre>{result.error_message}</pre>
              </div>
            )}

            {result.dockerfile_content && (
              <div className="dockerfile-box">
                <div className="dockerfile-header">
                  <h3>Generated Dockerfile</h3>
                  <div className="dockerfile-actions">
                    <button onClick={copyToClipboard} className="btn-secondary">
                      📋 Copy
                    </button>
                    <button onClick={downloadDockerfile} className="btn-secondary">
                      💾 Download
                    </button>
                  </div>
                </div>
                <pre className="dockerfile-content">
                  <code>{result.dockerfile_content}</code>
                </pre>
              </div>
            )}

            {result.build_output && (
              <details className="build-output">
                <summary>Build Output</summary>
                <pre><code>{result.build_output}</code></pre>
              </details>
            )}
          </div>
        )}
      </main>

      <footer className="footer">
        <p>DockerForge © 2024 | Build Dockerfiles with AI</p>
      </footer>
    </div>
  );
}

export default App;
