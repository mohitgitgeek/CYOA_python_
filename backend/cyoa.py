"""Choose Your Own Adventure — Flask backend.

Full-stack server for the CYOA game:
- REST API to play the branching story
- SQLite database (SQLAlchemy) recording every session and every choice
- A scikit-learn RandomForest that learns from past playthroughs and recommends
  the choice most likely to lead to a winning ending
- Serves a self-contained HTML frontend (play.html) at `/`

The React app in `../frontend` is an alternative client that can also talk to
this API (see its API_BASE), or run fully client-side from `storyData.js`.
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
import numpy as np
import os
import logging
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=BASE_DIR, static_url_path='')

db_path = os.path.join(BASE_DIR, 'cyoa.db')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path.replace('\\', '/')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

try:
    from flask_cors import CORS
    CORS(app)
except Exception:
    pass

logging.basicConfig(level=logging.INFO)

STORY_DATA = {
    "start": {"text": "You are in a dark forest. There are three paths in front of you.",
              "choices": {"1": {"text": "Take the misty left path", "next": "left_path"},
                          "2": {"text": "Take the middle path with strange mushrooms", "next": "mushroom_path"},
                          "3": {"text": "Take the right path with ancient ruins", "next": "right_path"}}},
    "left_path": {"text": "You encounter a friendly elf who offers you a choice of gifts.",
                  "choices": {"1": {"text": "Accept the mysterious glowing sword", "next": "sword_choice"},
                              "2": {"text": "Accept the ancient spellbook", "next": "spellbook_choice"},
                              "3": {"text": "Politely decline", "next": "elf_gift_decline"}}},
    "sword_choice": {"text": "The elf hands you the sword. As you grasp it...",
                     "choices": {"1": {"text": "Swing it to test its power", "next": "sword_test"},
                                 "2": {"text": "Thank the elf and continue your journey", "next": "sword_journey"}}},
    "sword_test": {"text": "The sword unleashes a powerful beam of light, revealing a hidden dragon's lair filled with treasure. You've discovered a legendary artifact! You win gloriously!",
                   "choices": {}, "is_ending": True, "outcome": "win"},
    "sword_journey": {"text": "As you travel, you encounter a village under attack by bandits. Your magical sword helps you defend the villagers, who reward you handsomely. You win!",
                      "choices": {}, "is_ending": True, "outcome": "win"},
    "spellbook_choice": {"text": "The spellbook glows with ancient power. You...",
                         "choices": {"1": {"text": "Try to cast a simple spell", "next": "spell_attempt"},
                                     "2": {"text": "Study it carefully first", "next": "spell_study"}}},
    "spell_attempt": {"text": "Your hasty spell backfires, turning you into a frog. The elf laughs and says the transformation will wear off... eventually. You lose!",
                      "choices": {}, "is_ending": True, "outcome": "lose"},
    "spell_study": {"text": "Your careful study reveals powerful protection spells. You become a renowned magic user in the realm. You win!",
                    "choices": {}, "is_ending": True, "outcome": "win"},
    "mushroom_path": {"text": "The glowing mushrooms seem to whisper ancient secrets. You notice...",
                      "choices": {"1": {"text": "A fairy ring of mushrooms", "next": "fairy_ring"},
                                  "2": {"text": "A trail of mushrooms leading deeper into the forest", "next": "mushroom_trail"},
                                  "3": {"text": "Pick some mushrooms to eat", "next": "eat_mushrooms"}}},
    "fairy_ring": {"text": "The fairies invite you to dance. You...",
                   "choices": {"1": {"text": "Join their dance", "next": "fairy_dance"},
                               "2": {"text": "Politely watch from outside the ring", "next": "fairy_watch"}}},
    "fairy_dance": {"text": "You dance with the fairies and they grant you the ability to speak with animals. Your new power leads you to countless adventures! You win!",
                    "choices": {}, "is_ending": True, "outcome": "win"},
    "fairy_watch": {"text": "The fairies appreciate your respectful distance and gift you with a magical compass that always points to adventure. You win!",
                    "choices": {}, "is_ending": True, "outcome": "win"},
    "mushroom_trail": {"text": "Following the trail, you discover...",
                       "choices": {"1": {"text": "A wizard's hidden cottage", "next": "wizard_cottage"},
                                   "2": {"text": "An underground gnome city", "next": "gnome_city"}}},
    "wizard_cottage": {"text": "The wizard takes you as an apprentice, teaching you the mysteries of the forest. You become a powerful forest sage. You win!",
                       "choices": {}, "is_ending": True, "outcome": "win"},
    "gnome_city": {"text": "The gnomes share their ancient mining secrets with you. You discover a new type of crystal that revolutionizes magic in the realm. You win!",
                   "choices": {}, "is_ending": True, "outcome": "win"},
    "eat_mushrooms": {"text": "The mushrooms were not meant for human consumption. You have vivid hallucinations and wake up three days later. You lose!",
                      "choices": {}, "is_ending": True, "outcome": "lose"},
    "right_path": {"text": "Among the ancient ruins, you find a mysterious temple.",
                   "choices": {"1": {"text": "Explore the temple's main chamber", "next": "temple_main"},
                               "2": {"text": "Search for secret passages", "next": "temple_secret"},
                               "3": {"text": "Examine the temple's inscriptions", "next": "temple_inscription"}}},
    "temple_main": {"text": "In the main chamber, you find an ancient artifact.",
                    "choices": {"1": {"text": "Take the artifact", "next": "take_artifact"},
                                "2": {"text": "Leave it on its pedestal", "next": "leave_artifact"}}},
    "take_artifact": {"text": "The temple begins to collapse! You barely escape with the artifact, but it grants you great power. You win!",
                      "choices": {}, "is_ending": True, "outcome": "win"},
    "leave_artifact": {"text": "Your respect for ancient treasures impresses the temple's guardian spirit. You become the temple's chosen protector. You win!",
                       "choices": {}, "is_ending": True, "outcome": "win"},
    "temple_secret": {"text": "You discover a hidden passage leading to...",
                      "choices": {"1": {"text": "An ancient library", "next": "ancient_library"},
                                  "2": {"text": "A treasure vault", "next": "treasure_vault"}}},
    "ancient_library": {"text": "The library contains scrolls of forgotten knowledge. You become a renowned scholar and adventurer. You win!",
                        "choices": {}, "is_ending": True, "outcome": "win"},
    "treasure_vault": {"text": "The vault triggers a trap! You're teleported outside the temple with nothing to show for your efforts. You lose!",
                       "choices": {}, "is_ending": True, "outcome": "lose"},
    "temple_inscription": {"text": "The inscriptions tell of a hidden power within the temple.",
                           "choices": {"1": {"text": "Perform the ritual described", "next": "perform_ritual"},
                                       "2": {"text": "Copy the inscriptions for later study", "next": "copy_inscriptions"}}},
    "perform_ritual": {"text": "The ritual summons an ancient spirit who grants you mystical powers. You win!",
                       "choices": {}, "is_ending": True, "outcome": "win"},
    "copy_inscriptions": {"text": "While copying the inscriptions, you accidentally trigger a curse. You lose!",
                          "choices": {}, "is_ending": True, "outcome": "lose"},
    "elf_gift_decline": {"text": "The elf is offended and casts a spell on you. You spend the next year speaking in rhymes. You lose!",
                         "choices": {}, "is_ending": True, "outcome": "lose"},
}


class GameSession(db.Model):
    __tablename__ = 'sessions'
    id = db.Column(db.Integer, primary_key=True)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    finished = db.Column(db.Boolean, default=False)
    outcome = db.Column(db.String(10))   # 'win' / 'lose'
    choices = db.relationship('ChoiceRecord', backref='session', lazy=True)


class ChoiceRecord(db.Model):
    __tablename__ = 'choices'
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('sessions.id'), nullable=False)
    state = db.Column(db.String(60), nullable=False)
    choice = db.Column(db.String(10), nullable=False)
    next_state = db.Column(db.String(60))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class GameML:
    """RandomForest that predicts P(win) for a (state, choice) pair, trained on
    completed playthroughs recorded in the database."""
    def __init__(self):
        self.model = None
        self.is_trained = False

    def train_from_db(self):
        from sklearn.ensemble import RandomForestClassifier
        # Build (features, label) from choices belonging to finished sessions.
        rows = (db.session.query(ChoiceRecord, GameSession)
                .join(GameSession, ChoiceRecord.session_id == GameSession.id)
                .filter(GameSession.finished.is_(True)).all())
        X, y = [], []
        for choice_rec, sess in rows:
            X.append([hash(choice_rec.state) % 100, int(choice_rec.choice)])
            y.append(1 if sess.outcome == 'win' else 0)
        if len(X) > 5 and len(set(y)) > 1:
            model = RandomForestClassifier(n_estimators=100, random_state=42)
            model.fit(np.array(X), np.array(y))
            self.model = model
            self.is_trained = True
            logging.info("GameML trained on %d samples.", len(X))

    def predict_best_choice(self, state):
        if not self.is_trained:
            return None
        choices = STORY_DATA[state]['choices'].keys()
        scores = []
        for choice in choices:
            p = self.model.predict_proba([[hash(state) % 100, int(choice)]])[0]
            win_p = p[list(self.model.classes_).index(1)] if 1 in self.model.classes_ else 0
            scores.append((choice, win_p))
        return max(scores, key=lambda x: x[1])[0] if scores else None


game_ml = GameML()

with app.app_context():
    db.create_all()
    game_ml.train_from_db()


def _recommendation(state):
    if STORY_DATA[state]['choices'] and game_ml.is_trained:
        return game_ml.predict_best_choice(state)
    return None


@app.route('/api/game/start', methods=['POST'])
def start_game():
    sess = GameSession()
    db.session.add(sess)
    db.session.commit()
    return jsonify({'session_id': sess.id, 'state': 'start',
                    'stateData': STORY_DATA['start'], 'recommendation': _recommendation('start')})


@app.route('/api/game/state', methods=['GET'])
def get_state():
    state = request.args.get('state', 'start')
    if state not in STORY_DATA:
        return jsonify({'error': 'unknown state'}), 404
    return jsonify({'state': state, 'stateData': STORY_DATA[state], 'recommendation': _recommendation(state)})


@app.route('/api/game/choice', methods=['POST'])
def make_choice():
    data = request.get_json() or {}
    current_state = data.get('state')
    choice = str(data.get('choice'))
    session_id = data.get('session_id')

    if current_state not in STORY_DATA or choice not in STORY_DATA[current_state]['choices']:
        return jsonify({'error': 'invalid choice'}), 400

    next_state = STORY_DATA[current_state]['choices'][choice]['next']
    next_state_data = STORY_DATA[next_state]

    # Record the choice against its session (create one if missing).
    sess = GameSession.query.get(session_id) if session_id else None
    if sess is None:
        sess = GameSession()
        db.session.add(sess)
        db.session.commit()
    db.session.add(ChoiceRecord(session_id=sess.id, state=current_state, choice=choice, next_state=next_state))

    if next_state_data.get('is_ending'):
        sess.finished = True
        sess.outcome = next_state_data.get('outcome')
        db.session.commit()
        game_ml.train_from_db()   # learn from the completed playthrough
    else:
        db.session.commit()

    return jsonify({'session_id': sess.id, 'state': next_state, 'stateData': next_state_data,
                    'recommendation': _recommendation(next_state)})


@app.route('/api/game/history')
def history():
    session_id = request.args.get('session_id')
    sess = GameSession.query.get(session_id) if session_id else None
    if not sess:
        return jsonify({'history': []})
    return jsonify({'session_id': sess.id, 'finished': sess.finished, 'outcome': sess.outcome,
                    'history': [{'state': c.state, 'choice': c.choice, 'next_state': c.next_state}
                                for c in sess.choices]})


@app.route('/api/stats')
def stats():
    total = GameSession.query.filter_by(finished=True).count()
    wins = GameSession.query.filter_by(finished=True, outcome='win').count()
    return jsonify({'completed_sessions': total, 'wins': wins, 'losses': total - wins,
                    'model_trained': game_ml.is_trained})


@app.route('/')
def index():
    return send_from_directory(BASE_DIR, 'play.html')


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5000'))
    app.run(host='0.0.0.0', port=port, debug=True)
