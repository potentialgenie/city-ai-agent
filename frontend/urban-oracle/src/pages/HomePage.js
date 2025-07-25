import React from 'react';
import MapComponent from '../components/MapComponent';
import Chatbot from '../components/Chatbot';

export default function HomePage() {
  const pageStyle = {
    display: 'flex',
    height: 'calc(100vh - 68px)', // Full viewport height minus header
  };
  
  const mapContainerStyle = {
    width: '67%', // 2/3
  };

  const chatContainerStyle = {
    width: '33%', // 1/3
  };

  return (
    <div style={pageStyle}>
      <div style={mapContainerStyle}>
        <MapComponent />
      </div>
      <div style={chatContainerStyle}>
        <Chatbot />
      </div>
    </div>
  );
}