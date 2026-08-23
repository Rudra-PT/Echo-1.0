import React from 'react';
import EchoWidget from './components/EchoWidget';

function App() {
  return (
    <div style={appStyles.container}>
      <EchoWidget />
    </div>
  );
}

const appStyles = {
  container: {
    minHeight: '100vh',
    width: '100vw',
    backgroundColor: '#0f0f17',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    padding: '20px',
    boxSizing: 'border-box',
  },
};

export default App;
