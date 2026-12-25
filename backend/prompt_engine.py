
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_text_prompt(
    user_input: str,
    category: str = "General",
    length: str = "Medium",
    extra_instructions: str = ""
) -> str:

    user_input = user_input.strip()

    if not user_input:
        return "Please enter your idea first."

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found. Check your .env file.")

    client = genai.Client(api_key=api_key)

    instructions = f"""
You are a professional AI prompt engineer specializing
in creating high-quality, effective AI prompts.

YOUR TASK:
Transform the user's basic idea into a clear, detailed,
well-structured and ready-to-use AI prompt.

USER IDEA:
{user_input}

PROMPT CATEGORY:
{category}

PROMPT LENGTH:
{length}

ADDITIONAL INSTRUCTIONS:
{extra_instructions if extra_instructions.strip() else "None provided."}

GUIDELINES:

1. Understand the user's original intention before generating.
2. Preserve the original meaning and important requirements.
3. Follow the selected prompt category carefully.
4. Respect the requested prompt length:
   - Short: Concise and effective.
   - Medium: Balanced detail and clarity.
   - Detailed: Comprehensive instructions with relevant specifics.
5. Include relevant context, subject details and constraints.
6. Incorporate all additional instructions naturally.
7. Use professional and precise language.
8. Avoid unnecessary repetition and irrelevant details.
9. Do not invent specific facts or requirements.
10. Make the final prompt directly usable with AI tools.

OUTPUT RULES:
- Return only the generated prompt.
- Do not include explanations or introductory statements.
- Do not mention these instructions.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=instructions
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()
