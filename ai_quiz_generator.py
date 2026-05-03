import json
import os
from groq import Groq
from dotenv import load_dotenv

# ---------------- LOAD ENV ----------------
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("❌ GROQ_API_KEY not found. Please set it in .env file")

client = Groq(api_key=API_KEY)


def generate_ai_quiz(topic, num_questions=15):
    """
    Generates a technical quiz with a strict requirement for given number of questions.
    """

    system_msg = (
        "You are a Senior Technical Instructor. "
        f"Generate a professional quiz consisting of EXACTLY {num_questions} "
        f"multiple-choice questions about {topic}."
    )

    prompt = f"""
    Task: Create a technical quiz on {topic}.
    Required Quantity: {num_questions} questions.
    
    Format: Return ONLY a JSON object with a single key "quiz" containing the list.
    
    JSON Structure:
    {{
      "quiz": [
        {{
          "question": "Clear technical question?",
          "options": ["Option A", "Option B", "Option C", "Option D"],
          "answer": "Option A",
          "explanation": "Why this answer is correct."
        }}
      ]
    }}
    
    Ensure all {num_questions} entries are unique and technically rigorous.
    """

    try:
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content
        data = json.loads(content)

        questions_list = []

        if isinstance(data, list):
            questions_list = data
        elif isinstance(data, dict):
            if "quiz" in data:
                questions_list = data["quiz"]
            elif "questions" in data:
                questions_list = data["questions"]
            else:
                for val in data.values():
                    if isinstance(val, list):
                        questions_list = val
                        break

        return questions_list[:num_questions]

    except Exception as e:
        print(f"Quiz Generation Error: {e}")
        return []