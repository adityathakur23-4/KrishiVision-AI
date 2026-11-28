#hii
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from knowledge_base.llm_engine import generate_advisory

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "krishivision_finetuned_best.keras"
CLASS_PATH = BASE_DIR / "dataset_info" / "class_names.json"

# Load trained CNN model
model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

# Load class names
with open(CLASS_PATH, "r", encoding="utf-8") as file:
    class_names = json.load(file)

app = FastAPI(
    title="KrishiVision AI",
    description="AI-powered crop disease detection and agricultural assistance",
    version="2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Welcome to KrishiVision AI",
        "status": "Backend is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model_loaded": True,
        "number_of_classes": len(class_names)
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):

    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPG, PNG or WEBP image."
        )

    try:
        image = Image.open(file.file).convert("RGB")
        image = image.resize((224, 224))

        image_array = np.array(image, dtype=np.float32)
        image_array = np.expand_dims(image_array, axis=0)

        predictions = model.predict(image_array, verbose=0)[0]
        top_indices = np.argsort(predictions)[::-1][:3]

        top_3 = [
            {
                "disease": class_names[int(i)],
                "confidence": round(float(predictions[i]) * 100, 2)
            }
            for i in top_indices
        ]

        best_index = int(top_indices[0])

        return {
            "success": True,
            "predicted_disease": class_names[best_index],
            "confidence": round(float(predictions[best_index]) * 100, 2),
            "top_3_predictions": top_3
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )


@app.post("/diagnose")
async def diagnose(file: UploadFile = File(...)):

    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPG, PNG or WEBP image."
        )

    try:
        # Step 1: Process image
        image = Image.open(file.file).convert("RGB")
        image = image.resize((224, 224))

        image_array = np.array(image, dtype=np.float32)
        image_array = np.expand_dims(image_array, axis=0)

        # Step 2: CNN disease prediction
        predictions = model.predict(image_array, verbose=0)[0]

        top_indices = np.argsort(predictions)[::-1][:3]
        best_index = int(top_indices[0])

        predicted_class = class_names[best_index]
        confidence = round(
            float(predictions[best_index]) * 100, 2
        )

        top_3 = [
            {
                "disease": class_names[int(i)],
                "confidence": round(float(predictions[i]) * 100, 2)
            }
            for i in top_indices
        ]

        # Step 3: Prepare agricultural knowledge response
        knowledge = {
            "status": "not_available",
            "message": "Agricultural information has not been retrieved yet.",
            "answer_context": None,
            "sources": [],
            "advisory": None,
            "llm_status": "not_used"
        }

        normalized_class = (
            predicted_class.replace("___", " ")
            .replace("_", " ")
        )

        is_tomato = "tomato" in predicted_class.lower()
        is_healthy = "healthy" in predicted_class.lower()

        # Step 4: Retrieve agricultural information using RAG
        if is_tomato and not is_healthy:

            try:
                from knowledge_base.rag_engine import (
                    get_disease_information
                )

                rag_question = (
                    f"How can {normalized_class} be managed?"
                )

                rag_result = get_disease_information(rag_question)

                if rag_result["disease"] and rag_result["sources"]:

                    knowledge.update({
                        "status": "found",
                        "message": "Agricultural information successfully retrieved.",
                        "detected_disease": rag_result["disease"],
                        "detected_intent": rag_result["intent"],
                        "answer_context": rag_result["answer_context"],
                        "sources": rag_result["sources"]
                    })

                    # Step 5: Generate farmer-friendly advisory using Llama
                    try:
                        advisory = generate_advisory(
                            rag_result["disease"],
                            rag_result["answer_context"]
                        )

                        knowledge["advisory"] = advisory
                        knowledge["llm_status"] = "success"

                    except Exception as llm_error:
                        knowledge["llm_status"] = "error"
                        knowledge["llm_error"] = str(llm_error)

                else:
                    knowledge["message"] = (
                        "No matching disease information was found "
                        "in the current knowledge base."
                    )

            except Exception as rag_error:
                knowledge["status"] = "error"
                knowledge["message"] = str(rag_error)

        elif is_healthy:
            knowledge["message"] = (
                "The CNN predicted a healthy leaf. "
                "Disease treatment information is not required."
            )

        else:
            knowledge["message"] = (
                "The current agricultural knowledge base contains "
                "tomato documentation only."
            )

        # Step 6: Return combined result
        return {
            "success": True,
            "predicted_disease": predicted_class,
            "confidence": confidence,
            "top_3_predictions": top_3,
            "agricultural_knowledge": knowledge
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Diagnosis failed: {str(error)}"
        )
