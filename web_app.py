from flask import Flask, render_template, jsonify
import database

app = Flask(__name__)

# Basic state variable for web UI to read
bot_state = {
    "is_running": False
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status')
def api_status():
    return jsonify({"bot_running": bot_state["is_running"]})

@app.route('/api/logs')
def api_logs():
    logs = database.get_recent_logs(100)
    return jsonify(logs)

@app.route('/api/trades')
def api_trades():
    trades = database.get_recent_trades(50)
    return jsonify(trades)

@app.route('/api/analytics')
def api_analytics():
    data = database.get_analytics()
    return jsonify(data)

def start_web_app():
    # Run quietly without overriding the main bot logs in console
    import logging
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)

    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

if __name__ == '__main__':
    start_web_app()
