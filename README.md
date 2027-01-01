# Voicaj · Local structured extraction

[Inspect a feedback request](https://danlikendy.github.io/local-llm-project/) · [Flask API](app.py) · [Hybrid extractor](hybrid_voicaj_llm.py) · [Route tests](tests/test_api.py)

Voicaj is a local prototype for turning Russian text into structured records. The Flask app uses HybridVoicajLLM. The hybrid path combines rules with Microsoft DialoGPT-small. The separate [rule-based module](voicaj_llm.py) has its own correction logic.

## Run locally

Use a clean Python 3.11 environment and synthetic inputs. Initial model loading may download weights.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000/ in the same browser origin. The development server binds to loopback with debug mode off. It creates a new session key on startup unless you provide VOICAJ_SECRET_KEY through the environment. Keep the service private. It has no account authentication.

## API and storage

| Endpoint | Behavior |
| --- | --- |
| POST /api/chat | Send a JSON message with json_mode set to true for extraction. Plain mode echoes the input. |
| GET /api/history | Read conversation history for the session. |
| POST /api/clear | Clear session messages. Feedback remains separate. |
| POST /api/feedback | Save a request, unverified prediction and comment for later review. |
| GET /api/models | List the loaded neural model, or an empty list if unavailable. |

Feedback requires nonblank strings in `user_input` and `feedback`. The optional `model_output` is stored as JSON in the feedback table of `chat_history.db`. A successful response reports `trained: false`. Clients that previously consumed `improved_output` should use the acknowledgement instead. Invalid fields return HTTP 400. A database failure returns HTTP 500.

The app limits request bodies to 256 KiB. Conversation records and comments can persist on disk. Avoid personal information in prompts, debug logs and examples. The HTTP route now keeps unreviewed output out of `voicaj_training_data.json`. Existing examples have not been relabeled.

## Test without model weights

```sh
python -m pip install Flask==2.3.3 pytest
python -m pytest -q tests/test_api.py tests/test_feedback.py
```

Route tests substitute a model and use a temporary database. The separate feedback test checks that vague feedback leaves a task’s due date and original record intact. Neither test measures extraction accuracy. For a quality comparison, freeze a Russian-language test set with reference dates and score field values separately from JSON syntax.
