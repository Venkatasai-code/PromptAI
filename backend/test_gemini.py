
from dotenv import load_dotenv
from google import genai

# Load the API key from the .env file
load_dotenv()

# Connect to Gemini
client = genai.Client()

# Send a test message
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Introduce yourself in one short sentence."
)

print("Gemini connection successful!")
print(response.text)

client.close()
