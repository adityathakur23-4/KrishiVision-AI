
import json
from pathlib import Path

import faiss
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INDEX_FILE = BASE_DIR / "faiss_index.bin"
METADATA_FILE = BASE_DIR / "vector_metadata.json"

MODEL_NAME = "all-MiniLM-L6-v2"

TOP_K = 3
MIN_SIMILARITY = 0.25


# ==========================================
# 2. LOAD RAG COMPONENTS
# ==========================================

print("Loading KrishiVision AI RAG engine...")

if not INDEX_FILE.exists():
    raise FileNotFoundError("FAISS index missing.")

if not METADATA_FILE.exists():
    raise FileNotFoundError("Vector metadata missing.")

model = SentenceTransformer(MODEL_NAME)

index = faiss.read_index(str(INDEX_FILE))

with open(METADATA_FILE, "r", encoding="utf-8") as file:
    metadata = json.load(file)

chunks = metadata["chunks"]

if index.ntotal != len(chunks):
    raise ValueError(
        "FAISS index and metadata chunk count do not match. "
        "Rebuild the vector database."
    )

print("RAG engine loaded successfully!")
print("Total indexed chunks:", index.ntotal)


# ==========================================
# 3. DISEASE DETECTION
# ==========================================

DISEASES = [
    "bacterial stem and fruit canker",
    "northern leaf blight",
    "cercospora leaf spot",
    "septoria leaf spot",
    "tomato spotted wilt disease",
    "tomato yellow leaf curl virus",
    "tomato leaf curl virus",
    "tomato mosaic virus",
    "cedar apple rust",
    "citrus greening",
    "powdery mildew",
    "common rust",
    "early blight",
    "late blight",
    "bacterial spot",
    "black rot",
    "apple scab",
    "leaf scorch",
    "target spot",
    "yellow leaf curl virus",
    "esca"
]


def detect_disease(question):

    question = question.lower()

    for disease in DISEASES:

        if disease in question:
            return disease

    return None


# ==========================================
# 4. QUESTION INTENT DETECTION
# ==========================================

INTENT_KEYWORDS = {

    "symptoms": [
        "symptom",
        "symptoms",
        "sign",
        "signs",
        "look like",
        "appearance",
        "damage symptoms"
    ],

    "treatment": [
        "treat",
        "treatment",
        "control",
        "manage",
        "management",
        "cure",
        "chemical",
        "spray"
    ],

    "prevention": [
        "prevent",
        "prevention",
        "avoid",
        "protect",
        "sanitation",
        "resistant",
        "crop rotation"
    ],

    "causes": [
        "cause",
        "causes",
        "caused",
        "pathogen",
        "organism",
        "fungus",
        "bacteria",
        "virus"
    ]
}


def detect_intent(question):

    question = question.lower()

    for intent, keywords in INTENT_KEYWORDS.items():

        if any(keyword in question for keyword in keywords):
            return intent

    return "general"


# ==========================================
# 5. INTENT RELEVANCE SCORING
# ==========================================

CHUNK_INTENT_KEYWORDS = {

    "symptoms": [
        "damage symptoms",
        "symptoms",
        "lesions",
        "spots",
        "yellowing",
        "disease symptoms"
    ],

    "treatment": [
        "cultural control",
        "chemical control",
        "management practices",
        "management measures",
        "spray",
        "fungicide",
        "treatment",
        "control measures"
    ],

    "prevention": [
        "prevention",
        "preventive measures",
        "sanitation",
        "resistant cultivars",
        "avoid planting",
        "crop rotation"
    ],

    "causes": [
        "pathogen",
        "causal organism",
        "caused by",
        "alternaria solani",
        "fungus",
        "bacteria",
        "virus"
    ]
}


def calculate_relevance(question_intent, chunk_text, similarity):

    text = chunk_text.lower()

    if question_intent == "general":
        return similarity

    keywords = CHUNK_INTENT_KEYWORDS[question_intent]

    matched_keywords = [
        keyword for keyword in keywords
        if keyword in text
    ]

    # Prioritize actual section headings
    if question_intent == "treatment":

        if "cultural control:" in text or "chemical control:" in text:
            return similarity + 0.30

    if question_intent == "symptoms":

        if "damage symptoms:" in text:
            return similarity + 0.30

    if question_intent == "prevention":

        if "preventive measures:" in text:
            return similarity + 0.30

    if matched_keywords:
        return similarity + 0.12

    return similarity - 0.08


# ==========================================
# 6. DISEASE-AWARE RETRIEVAL
# ==========================================

def retrieve_context(question, top_k=TOP_K):

    if not question.strip():
        return []

    detected_disease = detect_disease(question)
    detected_intent = detect_intent(question)

    embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Search all indexed chunks
    scores, indices = index.search(
        embedding,
        index.ntotal
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        chunk = chunks[idx]
        chunk_text = chunk["text"]
        chunk_lower = chunk_text.lower()

        # Filter by detected disease
        if detected_disease:

            if detected_disease not in chunk_lower:
                continue

        similarity = float(score)

        if similarity < MIN_SIMILARITY:
            continue

        relevance = calculate_relevance(
            detected_intent,
            chunk_text,
            similarity
        )

        results.append({

            "text": chunk_text,
            "source": chunk["source"],
            "page": chunk["page"],
            "similarity": round(similarity, 4),
            "relevance": round(relevance, 4)

        })

    results.sort(
        key=lambda item: item["relevance"],
        reverse=True
    )

    return results[:top_k]


# ==========================================
# 7. GENERATE RETRIEVED CONTEXT
# ==========================================

def get_disease_information(question):

    results = retrieve_context(question)

    detected_disease = detect_disease(question)
    detected_intent = detect_intent(question)

    if not results:

        return {

            "question": question,
            "disease": detected_disease,
            "intent": detected_intent,

            "answer_context":
                "No sufficiently relevant matching information "
                "was found in the current knowledge base.",

            "sources": []

        }

    context = []

    for result in results:

        context.append(
            f"""
Source: {result['source']}
Page: {result['page']}
Similarity: {result['similarity']}
Relevance score: {result['relevance']}

Information:
{result['text']}
"""
        )

    return {

        "question": question,
        "disease": detected_disease,
        "intent": detected_intent,
        "answer_context": "\n".join(context),

        "sources": [

            {
                "source": result["source"],
                "page": result["page"],
                "similarity": result["similarity"],
                "relevance": result["relevance"]
            }

            for result in results

        ]

    }


# ==========================================
# 8. TESTING INTERFACE
# ==========================================

if __name__ == "__main__":

    print("\n===================================")
    print("       KRISHIVISION AI RAG")
    print("===================================")

    while True:

        question = input(
            "\nAsk about a crop disease (type exit to stop): "
        )

        if question.strip().lower() == "exit":

            print("RAG testing completed!")
            break

        if not question.strip():

            print("Please enter a question.")
            continue

        response = get_disease_information(question)

        print("\nDetected disease:", response["disease"])
        print("Detected intent:", response["intent"])

        print("\nRETRIEVED CONTEXT:")
        print(response["answer_context"])

        print("\nSOURCES:")

        for source in response["sources"]:

            print(
                f"{source['source']} | "
                f"Page {source['page']} | "
                f"Similarity {source['similarity']} | "
                f"Relevance {source['relevance']}"
            )
