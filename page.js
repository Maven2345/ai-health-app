"use client";
import React, { useState } from 'react';

export default function PredictWidget() {
  const [symptoms, setSymptoms] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleDiagnosticSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    const symptomArray = symptoms.split(',').map(s => s.trim()).filter(s => s.length > 0);

    try {
      // Connects over the local network to your FastAPI server running on port 8000
      const response = await fetch('http://127.0.0.1:8000/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ symptoms: symptomArray }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to complete analysis.');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: '600px', margin: '50px auto', padding: '20px', fontFamily: 'sans-serif', border: '1px solid #ccc', borderRadius: '10px' }}>
      <h2>AI Healthcare Portal</h2>
      <form onSubmit={handleDiagnosticSubmit}>
        <label>Enter symptoms separated by commas:</label>
        <input 
          type="text" 
          style={{ width: '100%', padding: '10px', margin: '10px 0', boxSizing: 'border-box' }}
          placeholder="fever, chills, headache" 
          value={symptoms}
          onChange={(e) => setSymptoms(e.target.value)}
          required 
        />
        <button type="submit" disabled={loading} style={{ padding: '10px 20px', backgroundColor: '#0070f3', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer' }}>
          {loading ? 'Analyzing...' : 'Run Diagnostics'}
        </button>
      </form>

      {error && <p style={{ color: 'red' }}>⚠️ Error: {error}</p>}

      {result && (
        <div style={{ marginTop: '20px', padding: '10px', backgroundColor: '#f0f0f0', borderRadius: '5px' }}>
          <h3>Prognosis Match: {result.prognosis}</h3>
          <p>{result.description}</p>
          <h4>Recommended Precautions:</h4>
          <ul>
            {result.precautions.map((p, idx) => <li key={idx}>{p}</li>)}
          </ul>
        </div>
      )}
    </div>
  );
}