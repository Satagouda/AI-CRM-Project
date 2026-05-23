import { useState } from 'react';
import { useSelector } from 'react-redux';

const API_BASE_URL =
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1';

export default function InteractionForm() {
  const {
    formData,
    nextBestAction,
    complianceStatus,
    toolResults,
  } = useSelector((state) => state.interactions);

  const [saving, setSaving] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');
  const [errorMessage, setErrorMessage] = useState('');

  const handleSave = async () => {
    setSuccessMessage('');
    setErrorMessage('');

    if (!formData.hcp_id || !formData.interaction_date) {
      setErrorMessage(
        'Please extract interaction details before saving.'
      );
      return;
    }

    setSaving(true);

    try {
      const response = await fetch(`${API_BASE_URL}/interactions`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          hcp_id: formData.hcp_id || '',
          interaction_date: formData.interaction_date || '',
          topics_discussed: formData.topics_discussed || '',
          products_discussed: Array.isArray(formData.products_discussed)
            ? formData.products_discussed
            : formData.products_discussed
              ? [formData.products_discussed]
              : [],
          sentiment: formData.sentiment || 'neutral',
          follow_up_actions: Array.isArray(formData.follow_up_actions)
            ? formData.follow_up_actions
            : formData.follow_up_actions
              ? [formData.follow_up_actions]
              : [],
        }),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const result = await response.json();

      setSuccessMessage(
        `Interaction saved successfully. ID: ${result.interaction_id}`
      );
    } catch (error) {
      console.error('Save interaction failed:', error);
      setErrorMessage(
        'Failed to save interaction. Please ensure the backend is running.'
      );
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="card">
      <h2>Interaction Form</h2>

      <label>HCP Name</label>
      <input value={formData.hcp_id || ''} readOnly />

      <label>Date</label>
      <input value={formData.interaction_date || ''} readOnly />

      <label>Topics Discussed</label>
      <textarea
        rows="4"
        value={formData.topics_discussed || ''}
        readOnly
      />

      <label>Products Discussed</label>
      <textarea
        rows="2"
        value={
          Array.isArray(formData.products_discussed)
            ? formData.products_discussed.join(', ')
            : formData.products_discussed || ''
        }
        readOnly
      />

      <label>Sentiment</label>
      <input value={formData.sentiment || ''} readOnly />

      <label>Follow-up Actions</label>
      <textarea
        rows="3"
        value={
          Array.isArray(formData.follow_up_actions)
            ? formData.follow_up_actions.join('\n')
            : formData.follow_up_actions || ''
        }
        readOnly
      />

      {nextBestAction && (
        <>
          <label>Next Best Action</label>
          <textarea
            rows="2"
            value={nextBestAction}
            readOnly
          />
        </>
      )}

      {Object.keys(complianceStatus || {}).length > 0 && (
        <>
          <label>Compliance Status</label>
          <input
            value={
              complianceStatus.compliant
                ? 'Compliant'
                : 'Review Required'
            }
            readOnly
          />
        </>
      )}

      {Object.keys(toolResults || {}).length > 0 && (
        <>
          <label>Executed Tools</label>
          <textarea
            rows="5"
            value={Object.keys(toolResults).join('\n')}
            readOnly
          />
        </>
      )}

      <button
        type="button"
        onClick={handleSave}
        disabled={saving}
      >
        {saving ? 'Saving...' : 'Log Interaction'}
      </button>

      {successMessage && (
        <div
          style={{
            marginTop: '16px',
            padding: '12px',
            background: '#e8f5e9',
            color: '#2e7d32',
            borderRadius: '8px',
          }}
        >
          {successMessage}
        </div>
      )}

      {errorMessage && (
        <div
          style={{
            marginTop: '16px',
            padding: '12px',
            background: '#ffebee',
            color: '#c62828',
            borderRadius: '8px',
          }}
        >
          {errorMessage}
        </div>
      )}
    </div>
  );
}