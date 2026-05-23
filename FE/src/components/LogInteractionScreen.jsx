import { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import InteractionForm from './InteractionForm';
import ChatInterface from './ChatInterface';
import { initializeSession as initInteraction } from '../redux/slices/interactionSlice';
import { initializeSession as initChat } from '../redux/slices/chatSlice';

export default function LogInteractionScreen() {
  const dispatch = useDispatch();
  const { formData } = useSelector((state) => state.interactions);
  const { sessionId } = useSelector((state) => state.chat);

  useEffect(() => {
    dispatch(initInteraction());
    dispatch(initChat());
  }, [dispatch]);

  return (
    <div className="app">
      <h1>AI-First CRM – Log HCP Interaction</h1>
      <div className="layout">
        <InteractionForm formData={formData} />
        <ChatInterface sessionId={sessionId} />
      </div>
    </div>
  );
}
