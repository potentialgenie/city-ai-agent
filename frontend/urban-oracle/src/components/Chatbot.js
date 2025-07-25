import React, { useState } from 'react';
import { askChatbot } from '../services/api';

const styles = {
  container: { display: 'flex', flexDirection: 'column', height: '100%', backgroundColor: '#f7fafc', borderLeft: '1px solid #e2e8f0' },
  header: { padding: '1rem', backgroundColor: 'white', borderBottom: '1px solid #e2e8f0' },
  headerText: { fontSize: '1.125rem', fontWeight: '600', color: '#2d3748' },
  messagesContainer: { flex: 1, padding: '1rem', overflowY: 'auto' },
  messageWrapperUser: { display: 'flex', justifyContent: 'flex-end', marginBottom: '1rem' },
  messageWrapperAi: { display: 'flex', justifyContent: 'flex-start', marginBottom: '1rem' },
  userBubble: { backgroundColor: '#3182ce', color: 'white', padding: '0.5rem 1rem', borderRadius: '12px', maxWidth: '80%' },
  aiBubble: { backgroundColor: '#e2e8f0', color: '#2d3748', padding: '0.5rem 1rem', borderRadius: '12px', maxWidth: '80%' },
  inputArea: { padding: '1rem', borderTop: '1px solid #e2e8f0', backgroundColor: 'white', display: 'flex' },
  inputField: { flex: 1, padding: '0.5rem', border: '1px solid #cbd5e0', borderRadius: '4px', marginRight: '8px' },
  sendButton: { padding: '0.5rem 1rem', backgroundColor: '#3182ce', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
  disabledButton: { backgroundColor: '#a0aec0', cursor: 'not-allowed' },
};

export default function Chatbot() {
  const [messages, setMessages] = useState([
    { from: 'ai', text: "Hello! I'm the Urban Oracle. How can I help you navigate the city today?" }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = { from: 'user', text: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    const aiResponse = await askChatbot(input);
    const aiMessage = { from: 'ai', text: aiResponse };
    setMessages(prev => [...prev, userMessage, aiMessage]);
    setIsLoading(false);
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h2 style={styles.headerText}>Agentic AI Assistant</h2>
      </div>
      <div style={styles.messagesContainer}>
        {messages.map((msg, index) => (
          <div key={index} style={msg.from === 'user' ? styles.messageWrapperUser : styles.messageWrapperAi}>
            <div style={msg.from === 'user' ? styles.userBubble : styles.aiBubble}>
              {msg.text}
            </div>
          </div>
        ))}
        {isLoading && <div style={styles.messageWrapperAi}><div style={styles.aiBubble}>Thinking...</div></div>}
      </div>
      <div style={styles.inputArea}>
        <input
          type="text"
          style={styles.inputField}
          placeholder="Ask about traffic, events..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSend()}
          disabled={isLoading}
        />
        <button
          onClick={handleSend}
          disabled={isLoading}
          style={isLoading ? { ...styles.sendButton, ...styles.disabledButton } : styles.sendButton}
        >
          Send
        </button>
      </div>
    </div>
  );
}