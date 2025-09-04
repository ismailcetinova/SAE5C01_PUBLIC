from flask import Flask
from models.neo4j import neo4j_conn
from models.mongodb import mongo_conn
from routes.home_routes import home_bp
from routes.auth_routes import auth_bp
from routes.search_routes import search_bp
from routes.graph_routes import graph_bp
from flask_session import Session
from routes.profil_routes import profile_bp
from routes.graph_routes import graph_bp
from routes.definition_routes import definition_bp


app = Flask(__name__)
# 📌 Ajoute une clé secrète pour les sessions et les messages flash
app.secret_key = "NERO"

# 📌 Configuration de Flask-Session (Optionnel)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Enregistrement des blueprints
app.register_blueprint(home_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(search_bp)
app.register_blueprint(graph_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(definition_bp)


# Arrêter proprement les connexions aux bases de données
@app.teardown_appcontext
def close_db_connections(exception=None):
    #mongo_conn.client.close()
    #neo4j_conn.close()
    pass

if __name__ == "__main__":
    app.run(debug=True, port=8000, host="0.0.0.0")
