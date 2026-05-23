import { useState, useRef } from 'react';
import { useDispatch } from 'react-redux';
import {
  setExtractedData,
  setFormData,
  setNextBestAction,
  setComplianceStatus,
  setToolResults,
} from '../redux/slices/interactionSlice';

const API_BASE_URL =
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1';

export default function ChatInterface({ sessionId }) {
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [aiResponse, setAiResponse] = useState('');
  const [error, setError] = useState('');

  const dispatch = useDispatch();

  // ✅ useRef holds latest form data synchronously — no stale closures
  const latestFormData = useRef({
    hcp_id: '',
    interaction_date: '',
    topics_discussed: '',
    products_discussed: [],
    sentiment: '',
    follow_up_actions: [],
  });

  const handleSend = async () => {
    if (!message.trim()) return;

    setLoading(true);
    setError('');
    setAiResponse('');

    try {
      // ✅ Always reads current value — never stale
      const currentFormData = JSON.parse(
        JSON.stringify(latestFormData.current)
      );

      console.log('=== SENDING current_form_data ===', currentFormData);

      const bodyPayload = {
        session_id: sessionId,
        message: message.trim(),
        current_form_data: currentFormData,
      };

      console.log('=== BODY PAYLOAD ===', JSON.stringify(bodyPayload, null, 2));

      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(bodyPayload),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const result = await response.json();
      console.log('=== API RESPONSE ===', result);

      const extractedData = result.extracted_data || {};
      const formUpdates =
        result.form_updates && Object.keys(result.form_updates).length > 0
          ? result.form_updates
          : extractedData;

      // ✅ Update ref IMMEDIATELY and synchronously before any re-render
      latestFormData.current = {
        ...latestFormData.current,
        ...formUpdates,
      };
      console.log('=== REF UPDATED TO ===', latestFormData.current);

      // Update Redux for UI rendering
      dispatch(setExtractedData(extractedData));
      dispatch(setFormData(formUpdates));
      dispatch(setNextBestAction(result.next_best_action || ''));
      dispatch(setComplianceStatus(result.compliance_status || {}));
      dispatch(setToolResults(result.tool_results || {}));

      setAiResponse(
        result.response ||
          'I extracted the interaction details and auto-filled the form.'
      );

      setMessage('');
    } catch (err) {
      console.error('Chat API error:', err);
      setError(
        'Unable to process the message. Please ensure the backend is running.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2>AI Chat Interface</h2>

      <p>
        <strong>Session ID:</strong> {sessionId}
      </p>

      <textarea
        rows="8"
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        placeholder="Describe your interaction with the HCP..."
        disabled={loading}
      />

      <button
        onClick={handleSend}
        disabled={loading || !message.trim()}
      >
        {loading ? 'Processing...' : 'Extract & Auto-Fill'}
      </button>

      {aiResponse && (
        <div
          style={{
            marginTop: '16px',
            padding: '12px',
            background: '#e8f5e9',
            borderRadius: '8px',
          }}
        >
          {aiResponse}
        </div>
      )}

      {error && (
        <div
          style={{
            marginTop: '16px',
            padding: '12px',
            background: '#ffebee',
            color: '#c62828',
            borderRadius: '8px',
          }}
        >
          {error}
        </div>
      )}
    </div>
  );
}