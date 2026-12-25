from backend.prompt_engine import generate_text_prompt
from backend.image_engine import generate_image_prompt
from backend.video_engine import generate_video_prompt


def generate_unified_prompt(
    input_type,
    user_input="",
    image_path=None,
    video_path=None,
    category="General",
    length="Medium",
    extra_instructions="",
    image_mode="recreation",
):

    if input_type == "text":

        return generate_text_prompt(
            user_input=user_input,
            category=category,
            length=length,
            extra_instructions=extra_instructions,
        )

    elif input_type == "image":

        return generate_image_prompt(
            image_path=image_path,
            mode=image_mode
        )

    elif input_type == "video":

        return generate_video_prompt(video_path)

    else:
        raise ValueError("Invalid input type.")