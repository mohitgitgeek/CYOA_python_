import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import Button from './ui/button';
import { Alert, AlertDescription } from './ui/alert';
import storyData from '../storyData';

const AdventureGame = () => {
  const [gameState, setGameState] = useState('start');
  const [stateData, setStateData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [gameHistory, setGameHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);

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

    // Add current state to history
    setGameHistory(prev => [...prev, {
      state: gameState,
      text: stateData.text,
      choice: selectedChoice.text
    }]);

    setGameState(nextState);
    setStateData(nextStateData);
    setError(null);
  };

  const restartGame = () => {
    setGameState('start');
    setGameHistory([]);
    setError(null);
    fetchState('start');
  };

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