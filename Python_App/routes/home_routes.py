from flask import Blueprint, render_template
from models.mongodb import db

home_bp = Blueprint("home", __name__)

# 📌 Page principale affichant la liste des médicaments
@home_bp.route("/", endpoint="home_page")
def home_page():
    collection = db['extracted_texts']
    nom_medicaments = list(collection.find({}, {"_id": 0, "name_medicament": 1, "type": 1, "url": 1}))

    if not nom_medicaments:
        print("⚠ Aucun médicament récupéré depuis la base de données.")

    return render_template("medications/index.html", nom_medicaments=nom_medicaments)

# 📌 Page "Qui sommes-nous ?"
@home_bp.route("/whoarewe")
def who_are_we():
    return render_template("medications/whoarewe.html")
