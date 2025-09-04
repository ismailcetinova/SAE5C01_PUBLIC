from pymongo import MongoClient

# 📌 Connexion à MongoDB
mongo_conn = MongoClient("mongodb+srv://nerojeni:nerojeni@meditrack.erbv0.mongodb.net/?retryWrites=true&w=majority")
db = mongo_conn.meditrackConnectDB

# 📌 Collection pour stocker l'activité des utilisateurs
user_activity_collection = db["user_activity"]

class MongoDBConnection:
    def __init__(self, uri="mongodb+srv://icetinova:mongodb123$@meditrackdb.mongocluster.cosmos.azure.com/?tls=true&authMechanism=SCRAM-SHA-256&retrywrites=false&maxIdleTimeMS=120000", database_name="medicament"):
        try:
            self.client = MongoClient(uri)  # ✅ Connexion persistante
            self.db = self.client[database_name]
            print("✅ Connexion réussie à MongoDB")
        except Exception as e:
            print(f"❌ Erreur de connexion à MongoDB : {e}")
            self.db = None

    def get_connection(self):
        return self.db  # ✅ Retourne la connexion sans la fermer

# Connexion unique et réutilisable
mongo_conn = MongoDBConnection()
db = mongo_conn.get_connection()
