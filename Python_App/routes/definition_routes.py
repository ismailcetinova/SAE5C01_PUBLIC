from flask import Blueprint, request, jsonify
import requests, wikipedia

wikipedia.set_lang("fr")  # Définir la langue en français

definition_bp = Blueprint("definition", __name__)

@definition_bp.route("/definition", methods=["GET"])
def get_definition():
    terme = request.args.get("terme", "").strip()
    if not terme:
        return jsonify({"definition": "Aucun terme fourni."})

    try:
        # Wikipedia API
        response = requests.get(f"https://fr.wikipedia.org/api/rest_v1/page/summary/{terme}")
        if response.status_code == 200:
            data = response.json()
            if "extract" in data and data["extract"]:
                return jsonify({"definition": data["extract"]})
        
        # Fallback vers google
        google_url = f"https://www.google.com/search?q=Définition+{terme}"

        return jsonify({
            "definition": None,
            "fallback": f"<strong>Définition non trouvée.</strong><br>Vous pouvez consulter <a href='{google_url}' target='_blank'>la recherche sur Google</a>."
        })
    except Exception as e:
        return jsonify({"definition": None, "error": str(e)})
