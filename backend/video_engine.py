
import os
import time

from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_video_prompt(video_path: str) -> str:
    """Analyze an uploaded video and generate scene-by-scene prompts."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found. Check your .env file.")

    client = None
    uploaded_file = None

    instructions = """
You are an expert AI video analysis and prompt generation assistant.

Analyze the uploaded video carefully.

Identify the important scenes and describe them in chronological order.

For each scene, provide:

1. Approximate timestamp.
2. Main subjects and objects.
3. Actions and movements.
4. Background and environment.
5. Camera angle and camera movement.
6. Lighting, colors and visual style.
7. Important audio or speech details, if present.

After analyzing each scene, generate a detailed AI video-generation prompt
that can recreate its visual content.

Use this format:

SCENE 1
Timestamp:
Scene Description:
Camera Details:
Lighting and Visual Style:
Generated Video Prompt:

SCENE 2
Timestamp:
Scene Description:
Camera Details:
Lighting and Visual Style:
Generated Video Prompt:

Continue for all important scenes.

Finally, provide a short overall summary of the video.

Only describe details supported by the video.
Do not invent events or objects.
"""

    try:
        client = genai.Client(api_key=api_key)

        # Upload video to Gemini
        uploaded_file = client.files.upload(file=video_path)

        # Wait until Gemini finishes processing the video
        start_time = time.time()
        timeout = 300

        while (
            not uploaded_file.state
            or uploaded_file.state.name == "PROCESSING"
        ):
            if time.time() - start_time > timeout:
                raise TimeoutError("Video processing took too long.")

            time.sleep(5)

            uploaded_file = client.files.get(
                name=uploaded_file.name
            )

        if uploaded_file.state.name == "FAILED":
            raise RuntimeError("Gemini failed to process the video.")

        # Generate scene-by-scene analysis
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                uploaded_file,
                instructions
            ]
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text.strip()

    except Exception as error:
        raise RuntimeError(
            f"Video analysis failed: {error}"
        ) from error

    finally:
        # Delete the uploaded Gemini file when possible
        if client and uploaded_file:
            try:
                client.files.delete(name=uploaded_file.name)
            except Exception:
                pass

        if client:
            client.close()
