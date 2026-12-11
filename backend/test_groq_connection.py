import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

models = client.models.list()

print("Conexiune realizata cu succes!")
print("\nModele disponibile:\n")

for model in models.data:
    print(model.id)