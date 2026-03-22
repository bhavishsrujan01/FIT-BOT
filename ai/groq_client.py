from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Models
CHAT_MODEL = "llama-3.3-70b-versatile"
VISION_MODEL = "llama-3.2-90b-vision-preview"


def chat_completion(messages: list, model: str = CHAT_MODEL) -> str:
    """Send a list of messages to Groq and return the assistant's reply."""
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.7,
        max_tokens=1024,
    )
    return response.choices[0].message.content


def vision_completion(image_url: str, prompt: str, model: str = VISION_MODEL) -> str:
    """Send an image URL + prompt to Groq vision and return the response."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": image_url},
                    },
                ],
            }
        ],
        temperature=0.3,
        max_tokens=512,
    )
    return response.choices[0].message.content
