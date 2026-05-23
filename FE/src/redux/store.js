import { configureStore } from '@reduxjs/toolkit';
import interactionReducer from './slices/interactionSlice';
import chatReducer from './slices/chatSlice';
import hcpReducer from './slices/hcpSlice';
import uiReducer from './slices/uiSlice';

export default configureStore({
  reducer: {
    interactions: interactionReducer,
    chat: chatReducer,
    hcps: hcpReducer,
    ui: uiReducer,
  },
});
