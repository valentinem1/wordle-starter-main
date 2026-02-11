// NewGamePanel.jsx
import React from 'react'

export default function NewGamePanel({ length, setLength, startGame }) {
  return (
    <div className="new-game-container">
      <select value={length} onChange={e => setLength(+e.target.value)}>
        {[5, 6, 7, 8].map(n => (
          <option key={n}>{n}</option>
        ))}
      </select>

      <button onClick={startGame}>New Game</button>
    </div>
  )
}
