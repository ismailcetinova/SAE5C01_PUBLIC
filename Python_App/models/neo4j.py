from neo4j import GraphDatabase

class Neo4jConnection:
    def __init__(self, uri="bolt://localhost:7687", user="neo4j", password="rootroot", database="effetsindesirables"):
        try:
            self.driver = GraphDatabase.driver(uri, auth=(user, password))
            print("✅ Connexion réussie à Neo4j")
        except Exception as e:
            print(f"❌ Erreur de connexion à Neo4j : {e}")
            self.driver = None

    def query(self, query, parameters={}):
        if not self.driver:
            return []
        with self.driver.session() as session:
            return [record for record in session.run(query, parameters)]

# Connexion unique et persistante
neo4j_conn = Neo4jConnection()
