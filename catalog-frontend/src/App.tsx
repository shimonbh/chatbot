import React from 'react';
import ChatWidget from './ChatWidget';
import './App.css';

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>חנות מוצרי אלקטרוניקה</h1>
        <p>דף הדגמה לצ'אטבוט</p>
      </header>
      
      <main style={{ padding: '2rem', textAlign: 'center' }}>
        <p>הצ'אטבוט נמצא בפינה הימנית התחתונה.</p>
        <p>נסה לשאול אותו על טלוויזיות או מסכים.</p>
      </main>

      <ChatWidget />
    </div>
  );
}

export default App;
