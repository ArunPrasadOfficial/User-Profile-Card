# Profile Card Generator

Enter a name, bio and image URL to generate a profile card. Valid profiles are saved in SQLite.

`POST /profile` accepts JSON `{"name", "bio", "image_url"}`. All are required; name is limited
to 60 characters, bio to 200, and the URL must start with `https://`.
Invalid requests return 400 with a message for each field.

## Setup and run (Python 3.9+)

```bash
cd user-profile-card
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5002 in a browser. Press Ctrl+C to stop.
The SQLite file `profiles.db` is created automatically; delete it to reset the data.

## Tests

```bash
python -m unittest -v
```

`app.py` uses Flask's development server, intended for local use.
