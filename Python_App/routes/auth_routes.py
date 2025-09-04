from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId  # Pour manipuler l'ID MongoDB

# Initialisation du Blueprint
auth_bp = Blueprint("auth", __name__)

# Connexion à MongoDB Atlas
client = MongoClient("mongodb+srv://nerojeni:nerojeni@meditrack.erbv0.mongodb.net/?retryWrites=true&w=majority&appName=meditrack")
db = client.meditrackConnectDB  # Base de données
users_collection = db["USERS"]  # Collection des utilisateurs
user_activity_collection = db["user_activity"]  # Collection pour suivre l'activité utilisateur

### 📌 ROUTE : INSCRIPTION (Register)
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        if not username or not email or not password:
            flash("Veuillez remplir tous les champs.", "danger")
            return redirect(url_for("auth.register"))

        # Vérifier si l'utilisateur existe déjà
        existing_user = users_collection.find_one({"email": email})
        if existing_user:
            flash("Cet email est déjà utilisé.", "danger")
            return redirect(url_for("auth.register"))

        # Hacher le mot de passe avant l'insertion
        hashed_password = generate_password_hash(password)

        # Insérer dans la base MongoDB
        new_user = {
            "username": username,
            "email": email,
            "password": hashed_password
        }
        user_id = users_collection.insert_one(new_user).inserted_id

        flash("Inscription réussie ! Vous pouvez vous connecter.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")

### 📌 ROUTE : CONNEXION (Login)
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Gère la connexion utilisateur"""
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not password:
            flash("Veuillez remplir tous les champs.", "danger")
            return redirect(url_for("auth.login"))

        # 🔎 Recherche de l'utilisateur par email
        user = users_collection.find_one({"email": email})

        if user:
            print(f"🔍 Utilisateur trouvé : {user}")  # Debugging

        if user and check_password_hash(user["password"], password):
            # ✅ Stocker l'ID sous forme de string pour éviter les erreurs avec Flask
            session["user_id"] = str(user["_id"])  
            session["username"] = user["username"]

            flash("Connexion réussie !", "success")
            return redirect(url_for("profile.profile"))
        else:
            flash("Email ou mot de passe incorrect.", "danger")

    return render_template("auth/login.html")

### 📌 ROUTE : DÉCONNEXION (Logout)
@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Déconnexion réussie.", "info")
    return redirect(url_for("auth.login"))
