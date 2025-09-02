import pandas as pd
import os
from gpt4all import GPT4All

CANDIDATE_FILE = "candidates.csv"

# Ensure candidates.csv exists
if not os.path.exists(CANDIDATE_FILE):
    df = pd.DataFrame(columns=["Name", "Email", "Phone", "Experience", "Position", "Location", "TechStack", "Rating"])
    df.to_csv(CANDIDATE_FILE, index=False)

# Load GPT4All model (force CPU mode to avoid CUDA errors)
MODEL_PATH = r"C:\Users\jhasn\OneDrive\Desktop\Projects\HiringSaarthi\models\mistral-7b-openorca.gguf2.Q4_0.gguf"
model = GPT4All(MODEL_PATH, device="cpu")


def save_candidate_info(info_dict):
    """Save candidate info to CSV"""
    df = pd.read_csv(CANDIDATE_FILE)
    if "Rating" not in df.columns:
        df["Rating"] = ""
    df = pd.concat([df, pd.DataFrame([info_dict])], ignore_index=True)
    df.to_csv(CANDIDATE_FILE, index=False)


def update_candidate_rating(identifier, rating):
    """Update candidate's rating in CSV (use Email as unique identifier)"""
    df = pd.read_csv(CANDIDATE_FILE)
    if "Rating" not in df.columns:
        df["Rating"] = ""
    df.loc[df["Email"] == identifier, "Rating"] = rating
    df.to_csv(CANDIDATE_FILE, index=False)


def delete_candidate(identifier):
    """Permanently delete candidate by email"""
    df = pd.read_csv(CANDIDATE_FILE)
    df = df[df["Email"] != identifier]
    df.to_csv(CANDIDATE_FILE, index=False)


def generate_single_question(tech_stack: str, previous_qas: list = []):
    """
    Generate ONE technical question at a time,
    based on candidate's tech stack and past Q&A
    """
    past_context = ""
    for i, (q, a) in enumerate(previous_qas, 1):
        past_context += f"Q{i}: {q}\nA{i}: {a}\n"

    prompt = (
        f"You are an interviewer. The candidate’s skills are: {tech_stack}.\n"
        f"Here are the previous questions and answers:\n{past_context}\n"
        "Now, generate the NEXT interview question (only the question, short and clear)."
    )

    with model.chat_session():
        response = model.generate(prompt, max_tokens=100)

    return response.strip()
