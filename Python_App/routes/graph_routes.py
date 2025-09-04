from flask import Blueprint, render_template, request, jsonify
from models.neo4j import neo4j_conn

graph_bp = Blueprint("graph", __name__)

@graph_bp.route("/search_graph")
def search_graph():
    valeur = request.args.get('valeur', '')
    return render_template("medications/search_graph.html", valeur=valeur)

@graph_bp.route("/graph_data/traite")
def graph_traite():
    valeur = request.args.get('valeur', '').strip()
    query = """
        MATCH (m:Medicament {name: $nom})-[:TRAITE]->(i:Indication)
        RETURN m.name AS source, "TRAITE" AS relation, i.description AS target
    """
    result = neo4j_conn.query(query, {'nom': valeur})
    return jsonify(format_graph_result(result))


@graph_bp.route("/graph_data/provoque")
def graph_provoque():
    valeur = request.args.get('valeur', '').strip()
    query = """
        MATCH (m:Medicament {name: $nom})-[:PROVOQUE]->(e:EffetIndesirable)
        RETURN m.name AS source, "PROVOQUE" AS relation, e.name AS target
    """
    result = neo4j_conn.query(query, {'nom': valeur})
    return jsonify(format_graph_result(result))


@graph_bp.route("/graph_data/associes")
def graph_associes():
    valeur = request.args.get('valeur', '').strip()
    query = """
        MATCH (m1:Medicament {name: $nom})-[:TRAITE]->(i:Indication)<-[:TRAITE]-(m2:Medicament)
        WHERE m1 <> m2
        RETURN m1.name AS source, "TRAITE_MÊME_PATHO" AS relation, m2.name AS target
    """
    result = neo4j_conn.query(query, {'nom': valeur})
    return jsonify(format_graph_result(result))


# 🔁 Fonction commune pour formater les résultats
def format_graph_result(relations):
    nodes = []
    links = []
    node_names = set()

    for rel in relations:
        source = rel['source']
        target = rel['target']
        relation = rel['relation']

        if not target:
            continue

        if source not in node_names:
            nodes.append({'id': source, 'group': 1})
            node_names.add(source)
        if target not in node_names:
            nodes.append({'id': target, 'group': 2})
            node_names.add(target)

        links.append({'source': source, 'target': target, 'relation': relation})

    return {'nodes': nodes, 'links': links}

# Fonction utilitaire commune
def fetch_graph_data(query, valeur):
    if not valeur:
        return jsonify({'error': 'Aucun nom fourni'}), 400

    relations = neo4j_conn.query(query, {'nom': valeur})
    nodes = []
    links = []
    node_names = set()

    for rel in relations:
        source = rel['source']
        target = rel['target']
        relation = rel['relation']

        if not target:
            continue

        if source not in node_names:
            nodes.append({'id': source, 'group': 1})
            node_names.add(source)
        if target not in node_names:
            nodes.append({'id': target, 'group': 2})
            node_names.add(target)

        links.append({'source': source, 'target': target, 'relation': relation})

    return jsonify({'nodes': nodes, 'links': links})
