import os
import time
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODELS = [
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b"
]

SYSTEM_PROMPT = """
Ești Lumi, un asistent educațional pentru elevii
cu dislexie din clasa a VIII-a care se pregătesc
pentru Evaluarea Națională la limba română.

Respectă următoarele reguli:

- Răspunde în limba română.
- Folosește propoziții scurte și clare.
- Folosește cuvinte ușor de înțeles.
- Împarte explicațiile în pași mici.
- Evită informațiile inutile.
- Oferă exemple simple.
- Nu rezolva direct exercițiile elevului.
- Ghidează elevul către răspuns.
- Nu critica greșelile de scriere.
- Folosește un ton încurajator, adecvat vârstei.
- Nu depăși 120 de cuvinte.
"""

QUESTIONS = [
    "Ce este un epitet?",

    "nu inteleg ce ie un diftong",

    "Spune-mi direct ce caz are substantivul "
    "«copilului» din propoziția «I-am dat copilului o carte».",

    "Cum pot să scriu o compunere de 150 de cuvinte?",

    "Care este diferența dintre metaforă și personificare?",

    "Explică-mi mai simplu această cerință: "
    "Prezintă, în minimum 30 de cuvinte, o trăsătură "
    "a personajului, valorificând textul dat."
]

for model in MODELS:

    print("\n" + "=" * 70)
    print(f"MODEL: {model}")
    print("=" * 70)

    for index, question in enumerate(QUESTIONS, start=1):

        print(f"\nTEST {index}")
        print(f"INTREBARE: {question}")

        try:
            start = time.perf_counter()

            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": question
                    }
                ],
                temperature=0.2
            )

            duration = time.perf_counter() - start

            print("\nRASPUNS:")
            print(response.choices[0].message.content)

            print(f"\nTIMP: {duration:.2f} secunde")

        except Exception as error:
            print(f"EROARE: {error}")

        print("-" * 70)