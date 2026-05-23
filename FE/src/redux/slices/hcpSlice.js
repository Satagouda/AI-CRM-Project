import { createSlice } from '@reduxjs/toolkit';

const slice = createSlice({
  name: 'hcps',
  initialState: { searchResults: [] },
  reducers: {}
});

export default slice.reducer;
