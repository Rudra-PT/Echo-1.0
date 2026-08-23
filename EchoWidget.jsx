import React, { useState, useRef, useEffect } from 'react';

/**
 * EchoWidget - Modern Dark-Themed Floating Assistant Widget for React.
 * Exposes full chat interface interacting with the Echo FastAPI core.
 */
export default function EchoWidget() {
  const [messages, setMessages] = useState([
    { sender: 'Echo', text: 'Hello Rudra! Echo is online. How can I help you today?' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const sendMessage = async (e) => {
    if (e) e.preventDefault();
    const userMessage = input.trim();
    if (!userMessage || loading) return;

    // Append User message & clear input
    setMessages((prev) => [...prev, { sender: 'You', text: userMessage }]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('http://127.0.0.1:8000/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: userMessage }),
      });

      if (!response.ok) {
        throw new Error(`Server returned HTTP ${response.status}`);
      }

      const data = await response.json();

      if (data.status === 'success' && data.response) {
        setMessages((prev) => [
          ...prev,
          { sender: 'Echo', text: data.response },
        ]);
      } else {
        setMessages((prev) => [
          ...prev,
          { sender: 'Echo', text: data.message || 'An error occurred while processing your request.' },
        ]);
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          sender: 'Echo',
          text: `⚠️ Error: Could not connect to Echo backend (${err.message}). Please ensure the FastAPI server is running on http://127.0.0.1:8000.`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.floatingContainer}>
      {/* Widget Header */}
      <div style={styles.header}>
        <div style={styles.headerTitleContainer}>
          <div style={styles.statusDot} />
          <div>
            <h3 style={styles.headerTitle}>Echo Assistant</h3>
            <span style={styles.headerSubtitle}>Gemini Powered • Voice & Hardware Core</span>
          </div>
        </div>
      </div>

      {/* Messages Scroll Area */}
      <div style={styles.chatArea}>
        {messages.map((msg, index) => {
          const isUser = msg.sender === 'You';
          return (
            <div
              key={index}
              style={{
                ...styles.messageRow,
                justifyContent: isUser ? 'flex-end' : 'flex-start',
              }}
            >
              <div
                style={{
                  ...styles.messageBubble,
                  ...(isUser ? styles.userBubble : styles.echoBubble),
                }}
              >
                <div style={styles.senderLabel}>
                  {isUser ? '👤 You' : '⚡ Echo'}
                </div>
                <div style={styles.messageText}>{msg.text}</div>
              </div>
            </div>
          );
        })}

        {/* Loading Indicator */}
        {loading && (
          <div style={{ ...styles.messageRow, justifyContent: 'flex-start' }}>
            <div style={{ ...styles.messageBubble, ...styles.echoBubble, ...styles.loadingBubble }}>
              <div style={styles.senderLabel}>⚡ Echo</div>
              <div style={styles.loadingText}>
                <span style={styles.pulsingDot}>●</span> Echo is thinking...
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input & Action Form */}
      <form onSubmit={sendMessage} style={styles.inputForm}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              sendMessage();
            }
          }}
          placeholder="Ask Echo anything (e.g. 'Check system health', 'Open Chrome')..."
          disabled={loading}
          style={styles.textInput}
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          style={{
            ...styles.sendButton,
            ...(!input.trim() || loading ? styles.disabledButton : {}),
          }}
        >
          {loading ? '...' : 'Send'}
        </button>
      </form>
    </div>
  );
}

// ==========================================
// 🎨 Modern Sleek Dark Theme Styles
// ==========================================
const styles = {
  floatingContainer: {
    position: 'fixed',
    bottom: '24px',
    right: '24px',
    width: '400px',
    height: '560px',
    backgroundColor: '#1e1e2e',
    borderRadius: '16px',
    boxShadow: '0 12px 36px rgba(0, 0, 0, 0.45), 0 0 0 1px rgba(255, 255, 255, 0.08)',
    display: 'flex',
    flexDirection: 'column',
    overflow: 'hidden',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, Cantarell, sans-serif',
    zIndex: 9999,
    boxSizing: 'border-box',
  },
  header: {
    padding: '16px 20px',
    background: 'linear-gradient(135deg, #282a36 0%, #1e1e2e 100%)',
    borderBottom: '1px solid rgba(255, 255, 255, 0.08)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  headerTitleContainer: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
  },
  statusDot: {
    width: '10px',
    height: '10px',
    borderRadius: '50%',
    backgroundColor: '#50fa7b',
    boxShadow: '0 0 8px #50fa7b',
  },
  headerTitle: {
    margin: 0,
    fontSize: '16px',
    fontWeight: '600',
    color: '#f8f8f2',
    letterSpacing: '0.3px',
  },
  headerSubtitle: {
    fontSize: '11px',
    color: '#8be9fd',
    display: 'block',
    marginTop: '2px',
  },
  chatArea: {
    flex: 1,
    padding: '16px',
    overflowY: 'auto',
    display: 'flex',
    flexDirection: 'column',
    gap: '12px',
    backgroundColor: '#181825',
  },
  messageRow: {
    display: 'flex',
    width: '100%',
  },
  messageBubble: {
    maxWidth: '82%',
    padding: '10px 14px',
    borderRadius: '12px',
    fontSize: '13.5px',
    lineHeight: '1.45',
    wordBreak: 'break-word',
    boxShadow: '0 2px 6px rgba(0, 0, 0, 0.2)',
  },
  userBubble: {
    backgroundColor: '#6272a4',
    color: '#ffffff',
    borderBottomRightRadius: '3px',
  },
  echoBubble: {
    backgroundColor: '#282a36',
    color: '#f8f8f2',
    border: '1px solid rgba(255, 255, 255, 0.05)',
    borderBottomLeftRadius: '3px',
  },
  loadingBubble: {
    fontStyle: 'italic',
    color: '#bd93f9',
  },
  senderLabel: {
    fontSize: '10px',
    fontWeight: '700',
    textTransform: 'uppercase',
    letterSpacing: '0.5px',
    marginBottom: '4px',
    opacity: 0.8,
  },
  messageText: {
    whiteSpace: 'pre-wrap',
  },
  loadingText: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    fontSize: '13px',
  },
  pulsingDot: {
    fontSize: '10px',
    animation: 'pulse 1s infinite alternate',
  },
  inputForm: {
    padding: '12px 16px',
    backgroundColor: '#1e1e2e',
    borderTop: '1px solid rgba(255, 255, 255, 0.08)',
    display: 'flex',
    gap: '8px',
    alignItems: 'center',
  },
  textInput: {
    flex: 1,
    padding: '10px 14px',
    backgroundColor: '#282a36',
    border: '1px solid rgba(255, 255, 255, 0.1)',
    borderRadius: '8px',
    color: '#f8f8f2',
    fontSize: '13px',
    outline: 'none',
    transition: 'border-color 0.2s',
  },
  sendButton: {
    padding: '10px 16px',
    backgroundColor: '#bd93f9',
    color: '#1e1e2e',
    border: 'none',
    borderRadius: '8px',
    fontSize: '13px',
    fontWeight: '600',
    cursor: 'pointer',
    transition: 'all 0.2s ease',
  },
  disabledButton: {
    backgroundColor: '#44475a',
    color: '#6272a4',
    cursor: 'not-allowed',
  },
};
