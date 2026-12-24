# URL Shortener (Flask REST API)

> Small REST API that shortens links, redirects visitors and counts clicks.

## About

`POST` a long URL to get a short code, then visit `/<code>` to be redirected. Custom codes are supported, every redirect increments a click counter, and a stats endpoint reports usage. Data is stored in SQLite.

## Features

- Random 6-character codes generated with the `secrets` module
- Optional custom codes with validation and conflict detection
- Only http/https URLs are accepted
- Click statistics endpoint
- Application-factory pattern and tests using Flask's test client

## Tech stack

Python 3, Flask, SQLite

## Project structure

```text
url-shortener-flask/
├── app.py
├── demo.py              # exercises the API and saves a transcript
├── tests/test_app.py
├── requirements.txt
└── results/results.txt
```

## How to run

```bash
pip install -r requirements.txt
python app.py        # http://127.0.0.1:5000

curl -X POST http://127.0.0.1:5000/api/shorten \
     -H "Content-Type: application/json" \
     -d '{"url": "https://github.com/Sonikatk24", "custom_code": "myrepo"}'
curl -i http://127.0.0.1:5000/myrepo
curl http://127.0.0.1:5000/api/stats/myrepo
```

## Results

Transcript produced by `python demo.py`, which calls the API through Flask's test client.

**Program output**

![Program output - screenshot](results/output-screenshot.png)

<details>
<summary>Text version of the output</summary>

```text
(the random 6-character code differs on every run)
POST /api/shorten  (random code)
  HTTP 201  code length = 6
POST /api/shorten  (custom code 'myrepo')
  HTTP 201  {"code": "myrepo", "short_url": "http://localhost/myrepo", "url": "https://github.com/Sonikatk24"}
POST /api/shorten  (same custom code again)
  HTTP 409  {"error": "custom_code already taken"}
POST /api/shorten  (invalid url)
  HTTP 400  {"error": "Provide a valid http(s) URL"}
GET /myrepo  (x3 clicks)
  HTTP 302  (redirect -> https://github.com/Sonikatk24)
GET /api/stats/myrepo
  clicks = 3, url = https://github.com/Sonikatk24
GET /doesnotexist
  HTTP 404  {"error": "Not found"}
```

</details>

## Tests

```bash
python -m unittest discover -s tests
```

## Notes and limitations

- Runs with Flask's development server. For production use a WSGI server such as gunicorn and add rate limiting.

## Possible improvements

- Link expiry dates
- User accounts and per-user link lists
- Deploy with Docker

## Author

Sonika T K - [@Sonikatk24](https://github.com/Sonikatk24)

## License

MIT License. See [LICENSE](LICENSE).
