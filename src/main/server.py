from flask import Flask
from flask_cors import CORS

from src.main.routes import pedido_routes_bp

app = Flask(__name__)
CORS(app)
app.register_blueprint(pedido_routes_bp)
