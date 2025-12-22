# AeroStream Analytics - Airline Sentiment Analysis

Système complet d'analyse de sentiments pour les avis de compagnies aériennes avec pipeline batch et streaming.

## 📋 Table des matières
- [Architecture](#architecture)
- [Partie Batch](#partie-batch)
- [Partie Streaming](#partie-streaming)
- [Installation](#installation)
- [Utilisation](#utilisation)

## 🏗️ Architecture

### Vue d'ensemble
```
┌─────────────────────────────────────────────────────────────┐
│                      PARTIE BATCH                            │
├─────────────────────────────────────────────────────────────┤
│ Hugging Face → Nettoyage → Embeddings → ChromaDB → ML      │
│                                           │                  │
│                                           ↓                  │
│                                    Meilleur modèle           │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    PARTIE STREAMING                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Tweet Generator → API Prédiction → PostgreSQL              │
│        (8001)           (8000)           ↓                   │
│                                      Dashboard               │
│                                      (Streamlit)             │
│                           ↑                                  │
│                      Airflow DAG                             │
│                    (toutes les min)                          │
└─────────────────────────────────────────────────────────────┘
```

## 📊 Partie Batch

### Pipeline
1. **Chargement** : Dataset `7Xan7der7/us_airline_sentiment` (14,640 tweets)
2. **EDA** : Analyse classe imbalance (62.7% négatif, 21.2% neutre, 16.1% positif)
3. **Nettoyage** : Suppression doublons (213), URLs, mentions, ponctuation
4. **Normalisation** : Conversion minuscules
5. **Embeddings** : Sentence Transformers (`paraphrase-multilingual-MiniLM-L12-v2`)
6. **Stockage** : ChromaDB (collections train/test)
7. **Entraînement** : 4 modèles (LR, RF, SVM, XGBoost)
8. **Évaluation** : Métriques macro avg (F1, precision, recall, ROC-AUC)

### Résultats
| Modèle              | F1-Score | ROC-AUC | Accuracy |
|---------------------|----------|---------|----------|
| Linear SVM          | 0.7457   | 0.9133  | 81.5%    |
| Logistic Regression | 0.7295   | 0.9082  | 77.7%    |
| XGBoost             | 0.7293   | 0.9046  | 80.1%    |
| Random Forest       | 0.5999   | 0.8886  | 74.2%    |

**Meilleur modèle** : Linear SVM sauvegardé dans `best_model.pkl`

## 🌊 Partie Streaming

### Composants

**1. Tweet Generator** (`tweet_gen.py`)
- Génère tweets réalistes via API
- Endpoint: `GET /batch?batch_size=10`

**2. API Prédiction** (`api.py`)
- Charge le meilleur modèle
- Endpoint: `POST /predict`
- Input: `{"text": "..."}`
- Output: `{"sentiment": "...", "confidence": 0.xx}`

**3. Dashboard Streamlit** (`dashboard.py`)
- KPIs: Total tweets, Nb compagnies, % négatifs
- Graphiques: Volume, Satisfaction, Sentiments, Causes négatives
- Auto-refresh toutes les 2 secondes

**4. Airflow DAG** (`dag_airflow.py`)
- Orchestre le pipeline
- Exécution: toutes les minutes

## 🚀 Installation

### Prérequis
- Python 3.12+
- PostgreSQL
- pgAdmin (optionnel)

### Dépendances
```bash
pip install fastapi uvicorn sentence-transformers scikit-learn \
            xgboost chromadb psycopg2-binary streamlit pandas \
            apache-airflow faker
```

### Base de données
1. Créer base `airline_sentiment` dans pgAdmin
2. Exécuter `schema.sql`
3. Configurer mot de passe dans `dashboard.py`

## 📖 Utilisation

### 1. Partie Batch (Notebook)
```bash
jupyter notebook AeroStream_Analytics.ipynb
# Exécuter toutes les cellules
```

### 2. Partie Streaming

```bash
airflow standalone
# Executer le DAG depuis Web UI
```

## 📁 Structure du projet
```
AeroStream Analytics/
├── AeroStream_Analytics.ipynb  # Notebook batch
├── api.py                       # API prédiction
├── tweet_gen.py                 # Générateur tweets
├── dashboard.py                 # Dashboard Streamlit
├── dag_airflow.py              # DAG Airflow
├── schema.sql                   # Schéma PostgreSQL
├── best_model.pkl              # Modèle sauvegardé
├── label_encoder.pkl           # Encodeur labels
├── chroma_db/                  # Base vectorielle
└── README.md                   # Ce fichier
```

## 🎯 KPIs Dashboard
- Nombre total de tweets
- Nombre de compagnies aériennes
- Pourcentage de tweets négatifs
- Volume par compagnie
- Taux de satisfaction par compagnie
- Répartition des sentiments
- Principales causes de tweets négatifs

## 📝 Notes
- Le modèle utilise des embeddings de 384 dimensions
- Class imbalance géré via `class_weight='balanced'`
- Métriques macro avg pour éviter biais vers classe majoritaire
- Pipeline orchestré toutes les minutes via Airflow
