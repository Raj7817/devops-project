from flask import Flask
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

REQUESTS = Counter('app_requests_total', 'Total HTTP requests', ['endpoint'])

@app.route('/')
def home():
    REQUESTS.labels(endpoint='/').inc()
    app.logger.info("Home page accessed")
    return "<h1>Version 2 - Deployed automatically by Jenkins! 🎉</h1>"

@app.route('/health')
def health():
    REQUESTS.labels(endpoint='/health').inc()
    return {"status": "healthy"}

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
