
import { createSlice } from '@reduxjs/toolkit';
import { v4 as uuidv4 } from 'uuid';

const createInitialState = () => ({
  sessionId: uuidv4(),
  formData: {
    hcp_id: '',
    interaction_date: '',
    topics_discussed: '',
    products_discussed: [],
    sentiment: '',
    follow_up_actions: []
  },
  extractedData: {},
  nextBestAction: '',
  complianceStatus: {},
  toolResults: {}
});

const initialState = createInitialState();

const interactionSlice = createSlice({
  name: 'interactions',
  initialState,
  reducers: {
    // This action is required by LogInteractionScreen.jsx
    initializeSession(state) {
      const newState = createInitialState();

      state.sessionId = newState.sessionId;
      state.formData = newState.formData;
      state.extractedData = newState.extractedData;
      state.nextBestAction = newState.nextBestAction;
      state.complianceStatus = newState.complianceStatus;
      state.toolResults = newState.toolResults;
    },

    setFormData(state, action) {
      state.formData = {
        ...state.formData,
        ...action.payload
      };
    },

    setExtractedData(state, action) {
      state.extractedData = action.payload;
    },

    setNextBestAction(state, action) {
      state.nextBestAction = action.payload;
    },

    setComplianceStatus(state, action) {
      state.complianceStatus = action.payload;
    },

    setToolResults(state, action) {
      state.toolResults = action.payload;
    }
  }
});

export const {
  initializeSession,
  setFormData,
  setExtractedData,
  setNextBestAction,
  setComplianceStatus,
  setToolResults
} = interactionSlice.actions;

export default interactionSlice.reducer;