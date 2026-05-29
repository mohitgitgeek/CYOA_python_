import React, { useState, useEffect, useRef } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import Button from './ui/button';
import { Alert, AlertDescription } from './ui/alert';
import storyData from '../storyData';

// Optional backend. When reachable, choices are recorded to the database and an
// ML model recommends the best choice. When not, the game runs fully client-side
// from storyData (so the static build still works). Set REACT_APP_API_BASE to
// your backend URL (e.g. http://localhost:5000) to enable it.
const API_BASE = process.env.REACT_APP_API_BASE || '';

const AdventureGame = () => {
  const [gameState, setGameState] = useState('start');
  const [stateData, setStateData] = useState(null);
  const [recommendation, setRecommendation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [gameHistory, setGameHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);
  const sessionId = useRef(null);

  // Ask the backend for a choice recommendation for the given state (best effort).
  const fetchRecommendation = async (state) => {
    try {
      const res = await fetch(`${API_BASE}/api/game/state?state=${encodeURIComponent(state)}`);
      if (!res.ok) return;
      const data = await res.json();
      setRecommendation(data.recommendation || null);
    } catch (err) {
      setRecommendation(null);
    }
  };

  const fetchState = (state) => {
    setLoading(true);
    const currentStateData = storyData[state];
    if (!currentStateData) {
      setError('Failed to load game state');
      setLoading(false);
      return;
    }
    setStateData(currentStateData);
    setError(null);
    setLoading(false);
    fetchRecommendation(state);
  };

  // Record the choice with the backend (best effort) and return its recommendation.
  const recordChoice = async (state, choice) => {
    try {
      const res = await fetch(`${API_BASE}/api/game/choice`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId.current, state, choice }),
      });
      if (!res.ok) return;
      const data = await res.json();
      if (data.session_id) sessionId.current = data.session_id;
      setRecommendation(data.recommendation || null);
    } catch (err) {
      /* offline: ignore */
    }
  };

  const makeChoice = (choice) => {
    const selectedChoice = stateData?.choices?.[choice];
    if (!selectedChoice) {
      setError('Failed to process choice');
      return;
    }
    const nextState = selectedChoice.next;
    const nextStateData = storyData[nextState];
    if (!nextStateData) {
      setError('Failed to process choice');
      return;
    }

    recordChoice(gameState, choice);

    setGameHistory((prev) => [
      ...prev,
      { state: gameState, text: stateData.text, choice: selectedChoice.text },
    ]);
    setGameState(nextState);
    setStateData(nextStateData);
    setRecommendation(null);
    setError(null);
  };

  const restartGame = () => {
    setGameState('start');
    setGameHistory([]);
    setError(null);
    fetchState('start');
  };

  // Start a backend session once (best effort).
  useEffect(() => {
    (async () => {
      try {
        const res = await fetch(`${API_BASE}/api/game/start`, { method: 'POST' });
        if (res.ok) {
          const data = await res.json();
          sessionId.current = data.session_id;
          setRecommendation(data.recommendation || null);
        }
      } catch (err) {
        /* offline: ignore */
      }
    })();
  }, []);

  useEffect(() => {
    fetchState(gameState);
  }, [gameState]);

  const getOutcomeEmoji = (outcome) => {
    switch (outcome) {
      case 'win':
        return '🎉';
      case 'lose':
        return '💀';
      default:
        return '📜';
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-xl">Loading your adventure...</div>
      </div>
    );
  }

  if (error) {
    return (
      <Alert variant="destructive" className="max-w-lg mx-auto mt-8">
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="max-w-lg mx-auto mt-8">
      <Card>
        <CardHeader>
          <CardTitle>{stateData.text}</CardTitle>
        </CardHeader>
        <CardContent>
          {Object.keys(stateData.choices).map((choiceKey) => (
            <Button key={choiceKey} onClick={() => makeChoice(choiceKey)}>
              {stateData.choices[choiceKey].text}
              {recommendation === choiceKey ? ' ★ (AI suggests)' : ''}
            </Button>
          ))}
          {stateData.is_ending && (
            <div className="mt-4">
              <span>{getOutcomeEmoji(stateData.outcome)}</span>
              <Button onClick={restartGame}>Restart Game</Button>
            </div>
          )}
        </CardContent>
      </Card>
      {showHistory && (
        <div className="history">
          <h2>Game History</h2>
          <ul>
            {gameHistory.map((entry, index) => (
              <li key={index}>
                <strong>{entry.state}</strong>: {entry.text} (Choice: {entry.choice})
              </li>
            ))}
          </ul>
        </div>
      )}
      <Button onClick={() => setShowHistory(!showHistory)}>
        {showHistory ? 'Hide History' : 'Show History'}
      </Button>
    </div>
  );
};

export default AdventureGame;
