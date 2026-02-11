import { useState, useEffect } from 'react'
import './App.css'
import NewGamePanel from './NewGamePanel.jsx' // import the reusable component

const API = 'http://localhost:8000'

const KEYBOARD = [
  ['q','w','e','r','t','y','u','i','o','p'],
  ['a','s','d','f','g','h','j','k','l'],
  ['enter','z','x','c','v','b','n','m','back']
]

function App() {
  const [gameId, setGameId] = useState(null)
  const [length, setLength] = useState(5)
  const [guess, setGuess] = useState('')
  const [guesses, setGuesses] = useState([])
  const [status, setStatus] = useState('')
  const [letters, setLetters] = useState({})
  const [error, setError] = useState(null)

  /* ---------------- Keyboard Colors ---------------- */

  function updateLetterStates(result, word) {
    setLetters(prev => {
      const next = { ...prev }
      result.forEach((r, i) => {
        const c = word[i]
        // Preserve the highest priority color: green > yellow > gray
        if (!next[c] || r === 'green' || (r === 'yellow' && next[c] !== 'green')) {
          next[c] = r
        }
      })
      return next
    })
  }


  /* ---------------- Game Actions ---------------- */

  async function startGame() {
    try {
      setError(null)
      // Remove any previous game from localStorage
      localStorage.removeItem('wordleGame')
    
      const res = await fetch(`${API}/games?word_length=${length}`, { method: 'POST' })
      const data = await res.json()
  
      if (!res.ok) {
        setError("An error occur. Please try again.")
        return
      }
  
      setGameId(data.game_id)
      setGuesses([])
      setLetters({})
      setStatus('playing')
      setGuess('')
      setError(null)
  
      // Save the new game state
      localStorage.setItem('wordleGame', JSON.stringify({
        gameId: data.game_id,
        length,
        guesses: [],
        letters: {},
        status: 'playing',
        guess: ''
      }))
    } catch (err) {
      console.error(err)
      setError("Server unreachable")
    }
  }

  async function submitGuess() {
    if (guess.length !== length) return

    try {
      setError(null) // clear previous errors

      const res = await fetch(`${API}/games/${gameId}/guess?guess=${guess}`, {
        method: 'POST'
      })

      const payload = await res.json()

      if (!res.ok) {
        setError(payload.detail || "An error occur. Please try again.")
        return
      }

      // Successful guess
      setGuesses(prev => {
        const newGuesses = [...prev, payload]

        localStorage.setItem('wordleGame', JSON.stringify({
          gameId,
          length,
          guesses: newGuesses,
          letters,
          status,
          guess: ''
        }))

        return newGuesses
      })

      updateLetterStates(payload.result, payload.guess)
      setGuess('')
      setError(null)

      const state = await fetch(`${API}/games/${gameId}`).then(r => r.json())
      setStatus(state.status)

    } catch (err) {
      console.error(err)
      setError("Server unreachable")
    }
  }

  /* ---------------- Input Handling ---------------- */

  function handleKey(key) {
    if (status !== 'playing') return

    // clear error
    setError(null)

    if (key === 'enter') submitGuess()
    else if (key === 'back') setGuess(g => g.slice(0, -1))
    else if (/^[a-z]$/.test(key) && guess.length < length) {
      setGuess(g => g + key)
    }
  }

  /* Physical keyboard */

  useEffect(() => {
    function listener(e) {
      if (!gameId) return

      // Only handle letter/enter/backspace
      if (e.key === 'Enter') {
        e.preventDefault()       // <- Prevent default button click
        handleKey('enter')
      } else if (e.key === 'Backspace') {
        handleKey('back')
      } else {
        handleKey(e.key.toLowerCase())
      }
    }

    window.addEventListener('keydown', listener)
    return () => window.removeEventListener('keydown', listener)
  }, [gameId, guess, status])


  /* Load current game on page load */
  useEffect(() => {
    const saved = localStorage.getItem('wordleGame')
    if (saved) {
      const { gameId, length, guesses, letters, status, guess } = JSON.parse(saved)
      setGameId(gameId)
      setLength(length)
      setGuesses(guesses)
      setLetters(letters)
      setStatus(status)
      setGuess(guess || '')
    }
  }, [])

  /* ---------------- Render ---------------- */

  return (
    <div className="container">
      <h1>Wordle</h1>

      {/* New Game Panel (reusable) */}
      <NewGamePanel length={length} setLength={setLength} startGame={startGame} />
      {error && <div className="error">{error}</div>}
      {gameId && (
        <>
          {/* Grid */}

          <div className="grid">
            {Array.from({ length: length + 1 }).map((_, row) => {
              const g = guesses[row]
              return (
                <div key={row} className="row">
                  {Array.from({ length }).map((_, col) => {
                    let letter = ''
                    let color = ''

                    if (g) {
                      // Past guess
                      letter = g.guess[col] || ''
                      color = g.result[col] || ''
                    } else if (row === guesses.length) {
                      // Current guess
                      letter = guess[col] || ''
                    }

                    return <span key={col} className={`cell ${color}`}>{letter}</span>
                  })}
                </div>
              )
            })}
          </div>

          {/* Keyboard */}

          <div className="keyboard">
            {KEYBOARD.map((row, i) => (
              <div key={i}>
                {row.map(k => (
                  <button
                    key={k}
                    className={`key ${letters[k] || ''}`}
                    onClick={() => handleKey(k)}
                  >
                    {k === 'back' ? '⌫' : k}
                  </button>
                ))}
              </div>
            ))}
          </div>

          {status !== 'playing' && <h2>You {status}{status == 'won' ? "!" : "..."}</h2>}
        </>
      )}
    </div>
  )
}

export default App
