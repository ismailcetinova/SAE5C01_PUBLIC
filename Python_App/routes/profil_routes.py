from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash
from bson.objectid import ObjectId  # Conversion de l'ID pour MongoDB
from pymongo import MongoClient
from datetime import datetime

profile_bp = Blueprint("profile", __name__)

# Connexion à MongoDB
client = MongoClient("mongodb+srv://nerojeni:nerojeni@meditrack.erbv0.mongodb.net/?retryWrites=true&w=majority&appName=meditrack")
db = client.meditrackConnectDB  
users_collection = db["USERS"]
user_activity_collection = db["user_activity"]

@profile_bp.route("/profile", methods=["GET", "POST"])
def profile():
    """Page du profil utilisateur avec possibilité de mise à jour et affichage de l'historique"""
    if "user_id" not in session:
        flash("Vous devez être connecté pour accéder à votre profil.", "danger")
        return redirect(url_for("auth.login"))

    try:
        user_id = session["user_id"]
        print(f"🛠 Récupération du profil pour l'ID : {user_id}")  # Debugging

        # ✅ Convertir l'ID en ObjectId pour MongoDB
        user = users_collection.find_one({"_id": ObjectId(user_id)})

        if not user:
            flash("Utilisateur introuvable.", "danger")
            return redirect(url_for("auth.login"))

        print(f"✅ Utilisateur trouvé : {user}")  # Debugging

        # 🔥 Récupérer les recherches récentes de l'utilisateur
        search_history = list(user_activity_collection.find({"user_id": str(user_id)})
                              .sort("timestamp", -1).limit(10))

        print(f"🔍 Historique récupéré : {search_history}")  # Debugging

        # 🔄 Convertir les timestamps en format lisible
        for item in search_history:
            item["timestamp"] = datetime.utcfromtimestamp(float(item["timestamp"])).strftime('%Y-%m-%d %H:%M:%S')

        # 🔄 Gestion des mises à jour
        if request.method == "POST":
            new_username = request.form.get("username").strip()
            new_password = request.form.get("password").strip()

            updates = {}

            if new_username and new_username != user["username"]:
                updates["username"] = new_username
                session["username"] = new_username  # 🔥 Mise à jour immédiate de la session
                print(f"🔄 Mise à jour du nom d'utilisateur : {new_username}")  # Debugging

            if new_password:
                hashed_password = generate_password_hash(new_password)
                updates["password"] = hashed_password
                print("🔄 Mise à jour du mot de passe")  # Debugging

            if updates:
                users_collection.update_one({"_id": ObjectId(user_id)}, {"$set": updates})
                flash("Mise à jour réussie !", "success")
                print(f"✅ Mises à jour effectuées : {updates}")  # Debugging
                return redirect(url_for("profile.profile"))

        return render_template("medications/profile.html", user=user, search_history=search_history)

    except Exception as e:
        flash("Erreur lors du chargement du profil.", "danger")
        print(f"🔥 Erreur Profil : {str(e)}")  # Debugging
        return redirect(url_for("auth.login"))


@profile_bp.route("/logout")
def logout():
    """Déconnexion de l'utilisateur"""
    session.clear()
    flash("Déconnecté avec succès.", "info")
    return redirect(url_for("auth.login"))
