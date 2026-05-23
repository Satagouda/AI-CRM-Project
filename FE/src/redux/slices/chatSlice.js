import { createSlice } from '@reduxjs/toolkit';
import { v4 as uuidv4 } from 'uuid';

const slice = createSlice({
  name: 'chat',
  initialState: {
    sessionId: uuidv4()
  },
  reducers: {
    initializeSession(state) {
      state.sessionId = uuidv4();
    }
  }
});

export const { initializeSession } = slice.actions;
export default slice.reducer;
