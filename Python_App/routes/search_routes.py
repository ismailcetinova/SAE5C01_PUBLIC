from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, session
from models.mongodb import db
from models.mongodb import user_activity_collection
from models.neo4j import neo4j_conn
from bson.objectid import ObjectId
import re
import time
from modules.test_ia import resume_ia

search_bp = Blueprint("search", __name__)

# 📌 Fonction pour extraire uniquement la partie grossesse et allaitement
def extract_grossesse_text(full_text):
    """
    Extrait uniquement la partie grossesse et allaitement après "4.6 Fertilité, grossesse et allaitement Grossesse"
    jusqu'au prochain "4.6".
    """
    start_match = re.search(r'4\.6 Fertilité, grossesse et allaitement\s*Grossesse', full_text)
    if not start_match:
        return "Information sur la grossesse non disponible."

    start_index = start_match.end()  # Position après "Grossesse"

    # Trouver la fin de la section (le prochain "4.6")
    end_match = re.search(r'4\.6', full_text[start_index:], re.DOTALL)
    if not end_match:
        return full_text[start_index:].strip()  # Si pas trouvé, prendre tout après

    return full_text[start_index:start_index + end_match.start()].strip()  # Retourner uniquement la partie grossesse

# 📌 Autocomplétion des médicaments (MongoDB)
@search_bp.route('/autocomplete', methods=['GET'])
def autocomplete():
    collection = db['extracted_texts']
    valeur = request.args.get('valeur', '').strip()

    if valeur:
        query = {'name_medicament': {'$regex': f'^{valeur}', '$options': 'i'}}
        medicaments = list(collection.find(query, {'_id': 0, 'name_medicament': 1}).limit(5))
    else:
        medicaments = []

    return jsonify(medicaments)

# 📌 Vérifier l'existence des labels en base Neo4j
def get_existing_labels():
    query = "CALL db.labels()"
    labels = [row["label"] for row in neo4j_conn.query(query)]
    return labels

@search_bp.route("/search", methods=["GET", "POST"])
def search():
    valeur = request.form.get("valeur", "").strip()

    if not valeur:
        return render_template('medications/search_result.html', 
                               nom_medicaments=[], 
                               indications=[], 
                               effets=[], 
                               grossesses=[],
                               message="Aucun terme de recherche saisi.")

    nom_medicaments = []
    indications = []
    effets = []

    start_time = time.time()  # ⏳ Démarrer le chronomètre
    
    # 🔎 Recherche dans MongoDB (Infos Médicament)
    collection = db["extracted_texts"]
    query = {"name_medicament": {"$regex": valeur, "$options": "i"}}
    nom_medicaments = list(collection.find(query, {
        "_id": 1,
        "name_medicament": 1,
        "type": 1,
        "url": 1,
        "contre_indication": 1,
        "effet_indesirable": 1,
        "grossesse": 1
    }))

    # 🔎 Vérifier les labels disponibles en Neo4j
    existing_labels = get_existing_labels()
    indication_label = "Indication" if "Indication" in existing_labels else None

    # 🔎 Recherche des indications traitées (Neo4j)
    if indication_label:
        query_neo4j_indications = f"""
        MATCH (m:Medicament {{name: $nom}})-[:TRAITE]->(i:{indication_label})
        RETURN i.description AS indication
        """
        indications = [row["indication"] for row in neo4j_conn.query(query_neo4j_indications, {"nom": valeur})]

    # 🔎 Recherche des effets indésirables (Neo4j)
    query_neo4j_effets = """
    MATCH (m:Medicament {name: $nom})-[:PROVOQUE]->(e:EffetIndesirable)
    RETURN e.name AS effet
    """
    effets_query = neo4j_conn.query(query_neo4j_effets, {"nom": valeur})
    effets = list(set(row["effet"] for row in effets_query if row["effet"]))  # suppression des doublons

    # 📌 Extraction propre du texte grossesse
    grossesses = []
    for doc in nom_medicaments:
        if 'grossesse' in doc and doc['grossesse']:
            grossesse_text = extract_grossesse_text(doc['grossesse'])
            if grossesse_text.strip():  # Vérifie qu'il y a bien du contenu à afficher
                grossesses.append(grossesse_text)

    end_time = time.time()  # ⏳ Fin du chronomètre
    execution_time = round(end_time - start_time, 3)  # Temps en secondes

    # 📌 Enregistrement de l’activité utilisateur
    if "user_id" in session:
        user_activity_collection.insert_one({
            "user_id": session["user_id"],
            "action": "Recherche de médicament",
            "medicament": valeur,
            "execution_time": execution_time,
            "timestamp": time.time()
        })

    message = "Résultats trouvés." if nom_medicaments or indications or effets else "Aucun résultat trouvé."

    return render_template('medications/search_result.html',
                           valeur=valeur,
                           nom_medicaments=nom_medicaments, 
                           indications=indications, 
                           effets=effets,
                           grossesses=grossesses, 
                           message=message)

# 📌 Détails d’un médicament spécifique (MongoDB)
@search_bp.route("/medicament/<id>")
def medicament_detail(id):
    collection = db['extracted_texts']
    try:
        medicament = collection.find_one({"_id": ObjectId(id)})

        if medicament:
            medicament['_id'] = str(medicament['_id'])
            return render_template("medicament.html", medicament=medicament)
        else:
            return "Médicament non trouvé", 404
    except:
        return "ID invalide", 400
    
@search_bp.route("/ia", methods=["POST"])
def ia():
    try:
        nom_medicament = request.args.get("nom_medicament")
        valeur = request.args.get("valeur")
        print(nom_medicament)
        resume = resume_ia(nom_medicament)
        flash(resume)

        # 📌 Enregistrement de l'utilisation de l'IA
        if "user_id" in session:
            user_activity_collection.insert_one({
                "user_id": session["user_id"],
                "action": "Utilisation IA",
                "medicament": nom_medicament,
                "timestamp": time.time()
            })

        return redirect(url_for('search.search', valeur=valeur))
    except Exception as e:
        print("Erreur" + str(e))
        return render_template("medications/search_result.html", message="Erreur lors de la recherche IA")
