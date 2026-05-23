import { createSlice } from '@reduxjs/toolkit';

const slice = createSlice({
  name: 'ui',
  initialState: { darkMode: false },
  reducers: {}
});

export default slice.reducer;
