from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from typing import List

app = FastAPI()

# This is crucial so your frontend at port 3000 can talk to port 8000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for your Random Forest Model
model = None
label_encoder = None
symptom_columns = []
symptom_descriptions = {}
symptom_precautions = {}

@app.on_event("startup")
def load_and_train_model():
    global model, label_encoder, symptom_columns, symptom_descriptions, symptom_precautions
    try:
        # Load your data matching your folder paths
        training_df = pd.read_csv("Data/Training.csv")
        desc_df = pd.read_csv("MasterData/symptom_Description.csv")
        prec_df = pd.read_csv("MasterData/symptom_precaution.csv")
        
        for _, row in desc_df.iterrows():
            symptom_descriptions[row['Disease']] = row['Description']
        for _, row in prec_df.iterrows():
            symptom_precautions[row['Disease']] = [
                row['Precaution_1'], row['Precaution_2'], row['Precaution_3'], row['Precaution_4']
            ]

        X = training_df.drop('prognosis', axis=1)
        y = training_df['prognosis']
        symptom_columns = list(X.columns)

        label_encoder = LabelEncoder()
        y_encoded = label_encoder.fit_transform(y)

        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X, y_encoded)
        print("🚀 Machine Learning model trained and live!")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

class PredictionRequest(BaseModel):
    symptoms: List[str]

@app.post("/api/predict")
def predict(request: PredictionRequest):
    input_vector = np.zeros(len(symptom_columns))
    symptoms_found = False
    for symptom in request.symptoms:
        formatted = symptom.strip().replace(" ", "_").lower()
        if formatted in symptom_columns:
            idx = symptom_columns.index(formatted)
            input_vector[idx] = 1
            symptoms_found = True

    if not symptoms_found:
        raise HTTPException(status_code=400, detail="No matching symptoms found.")

    pred_idx = model.predict([input_vector])[0]
    predicted_disease = label_encoder.inverse_transform([pred_idx])[0]

    return {
        "prognosis": predicted_disease,
        "description": symptom_descriptions.get(predicted_disease, "No description available."),
        "precautions": [p for p in symptom_precautions.get(predicted_disease, []) if pd.notna(p)]
    }