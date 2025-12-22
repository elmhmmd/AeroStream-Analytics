from fastapi import FastAPI
from sentence_transformers import SentenceTransformer
import joblib
import re

app = FastAPI()

model = joblib.load('best_model.pkl')
label_encoder = joblib.load('label_encoder.pkl')
embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

def clean_text(text):
    text = re.sub(r'http\S+|www\S+', '', text)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text.lower()

@app.post("/predict")
def predict(data: dict):
    cleaned = clean_text(data['text'])
    embedding = embedding_model.encode([cleaned])
    prediction = model.predict(embedding)[0]
    probabilities = model.predict_proba(embedding)[0]

    return {
        "sentiment": label_encoder.inverse_transform([prediction])[0],
        "confidence": float(probabilities[prediction])
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
