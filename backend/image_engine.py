
import os
from dotenv import load_dotenv
from google import genai
from PIL import Image

load_dotenv()


def generate_image_prompt(image_path: str, mode: str = "recreation") -> str:
    """Analyze an uploaded image using the selected mode."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found. Check your .env file.")

    instructions = {
        "description": """
You are an expert visual image analyst.

Analyze the uploaded image and provide an accurate,
detailed description of everything clearly visible.

Include:
1. Main subjects and important objects.
2. Appearance, shapes, colors and positions.
3. Background and surrounding environment.
4. Activities or interactions visible in the image.
5. Lighting, shadows and overall composition.
6. Text or symbols, if clearly readable.
7. Overall atmosphere and mood.

IMPORTANT:
- Describe only details supported by the image.
- Do not invent objects, events or background details.
- Distinguish uncertain details from clearly visible ones.
- Organize the description into meaningful sections.
- Return only the image description.
""",

        "recreation": """
You are a professional AI image prompt engineer.

Analyze the uploaded image and create a detailed,
high-quality prompt that can recreate its visual appearance.

Analyze:
1. Main subject and its visual characteristics.
2. Subject positioning and composition.
3. Camera angle, perspective and framing.
4. Lighting direction, intensity and shadows.
5. Color palette and contrast.
6. Textures, materials and fine details.
7. Background and environment.
8. Artistic style, atmosphere and mood.

REQUIREMENTS:
- Preserve the original visual composition.
- Describe important spatial relationships.
- Include relevant photographic or artistic details.
- Avoid adding unrelated objects or elements.
- Do not invent details that cannot be reasonably
  identified from the image.
- Make the result directly usable in an AI image generator.

Return only the generated recreation prompt.
""",

        "style": """
You are an expert digital artist and visual style analyst.

Analyze the uploaded image specifically for its artistic
and visual characteristics.

Include:
1. Overall artistic or photographic style.
2. Color palette and color relationships.
3. Lighting techniques and shadow treatment.
4. Composition and visual balance.
5. Textures, patterns and materials.
6. Camera characteristics, if applicable.
7. Artistic techniques and rendering methods.
8. Overall visual atmosphere and mood.

REQUIREMENTS:
- Focus on HOW the image is visually created,
  not just WHAT it contains.
- Separate artistic characteristics from subject details.
- Avoid unsupported assumptions about the creator
  or tools used.
- Provide clear, practical style descriptions.

Return only the organized style analysis.
"""
    }   


    if mode not in instructions:
        raise ValueError("Invalid image analysis mode.")

    try:
        image = Image.open(image_path)
        image.verify()

        image = Image.open(image_path)
        image = image.convert("RGB")

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[instructions[mode], image]
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text.strip()

    except Exception as error:
        raise RuntimeError(f"Image analysis failed: {error}") from error

    finally:
        if "image" in locals():
            image.close()
        if "client" in locals():
            client.close()
