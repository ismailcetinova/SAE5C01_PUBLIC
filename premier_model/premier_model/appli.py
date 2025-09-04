import streamlit as st
import model_supervise
from gensim.models.doc2vec import TaggedDocument
import model_non_supervise

st.title("Text Classification App")

# Sélection du classificateur
classifier_choice = st.selectbox("Choisissez le classificateur", ["Unsupervised Text Classification", "Multi-Class Text Classification"])

# Saisie du texte
new_text = st.text_input("Entrez une phrase :")

if st.button("Classer"):
    if classifier_choice == "Lbl2Vec":
        preprocessed_text = model_non_supervise.tokenize(new_text)
        new_tagged_doc = TaggedDocument(preprocessed_text, ['new_doc'])
        new_docs_lbl_similarities = model_non_supervise.Lbl2Vec_model.predict_new_docs(tagged_docs=[new_tagged_doc])
        predicted_class_name = new_docs_lbl_similarities['most_similar_label'].iloc[0]
        st.write("Le texte appartient à la classe (Lbl2Vec) :", predicted_class_name)
    elif classifier_choice == "Modèle supervisé":
        predicted_class = model_supervise.clf.predict(model_supervise.count_vect.transform([new_text]))
        st.write("Le texte appartient à la classe (Modèle supervisé) :", predicted_class[0])
