# 🤖 HiringSaarthi – AI-Powered Hiring Assistant

HiringSaarthi is an **AI-powered chatbot** built with **Streamlit** and **GPT4All (Mistral model)** to assist recruiters in interviewing candidates.  
It collects candidate details, asks technical interview questions **one by one**, and provides a recruiter dashboard to manage candidates.

---

## ✨ Features

- 📝 **Candidate Chat**
  - Collects candidate information (Name, Email, Phone, Experience, Position, Location, Tech Stack).
  - Starts a **technical interview** with AI-generated questions (one at a time).
  - Stores candidate responses in `candidates.csv`.

- 📊 **Recruiter Dashboard**
  - View all candidate profiles.
  - Filter by **Position, Experience, Tech Stack, Rating**.
  - ⭐ Rate candidates (1–5 stars).
  - 🗑️ Delete candidates with confirmation.
  - 📥 Export filtered candidate data to CSV.

- ⚡ **Offline AI Interviewer**
  - Uses **GPT4All** with the **Mistral-7B OpenOrca model**.
  - Works entirely **offline** (no API keys required).
  - Runs on CPU by default (works on Intel/AMD laptops without GPU).

---

## 📂 Project Structure

