from flask import Flask, jsonify, render_template
from routes.vitals import vitals_bp
from routes.notes import notes_bp
from routes.imaging import imaging_bp
from routes.logs import logs_bp
from routes.analytics import analytics_bp

app = Flask(__name__)

# Register blueprints
app.register_blueprint(vitals_bp, url_prefix='/vitals')
app.register_blueprint(notes_bp, url_prefix='/notes')
app.register_blueprint(imaging_bp, url_prefix='/imaging')
app.register_blueprint(logs_bp, url_prefix='/logs')
app.register_blueprint(analytics_bp, url_prefix='/analytics')

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

# Error Handler
@app.errorhandler(404)
def not_found(e):
    return jsonify(error=str(e)), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify(error="Internal server error"), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
