import os
import re
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.messages import HumanMessage, SystemMessage
from schemas import StoryResponse, VoiceStoryResponse
from database import get_db_connection

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

class QuotaExceededError(RuntimeError):
    """Raised when the AI provider's daily quota is exhausted."""
    pass

def _is_quota_error(exc):
    msg = str(exc).lower()
    return "resource_exhausted" in msg or "429" in msg or "quota" in msg

def _strip_code_fences(text):
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()

def _wrap_error(exc, context):
    if _is_quota_error(exc):
        raise QuotaExceededError(
            "Daily AI quota is over. You can retry after 24 hours."
        ) from exc
    raise RuntimeError(f"{context}: {str(exc)}") from exc

def generate_story(prompt, language="English"):
    if not API_KEY:
        raise ValueError("API Key not configured. Please add it to your .env file.")

    try:
        # Initialize LLM
        llm = ChatGoogleGenerativeAI(model=MODEL_NAME, google_api_key=API_KEY, max_retries=0)
        parser = PydanticOutputParser(pydantic_object=StoryResponse)

        system_prompt = (
            f"You are a master storyteller. Generate a short, engaging story in {language} based on the user's prompt. "
            f"You must respond ONLY with a valid JSON object containing the story, a moral, a summary, key points to remember, and 3-4 specific follow-up questions. "
            f"Additionally, ensure the story is suitable for all ages and culturally sensitive. "
            f"{parser.get_format_instructions()}"
        )

        response = llm.invoke([
            ("system", system_prompt),
            ("human", prompt)
        ])

        # Handle different response formats from different model versions
        content = response.content
        if isinstance(content, list):
            # Extract text from structured response
            content = content[0].get('text', str(content)) if content else str(content)

        return parser.parse(_strip_code_fences(str(content)))
    except QuotaExceededError:
        raise
    except Exception as e:
        _wrap_error(e, "AI Error")

def generate_story_from_audio(audio_bytes, mime_type="audio/wav", language="English", text_hint=None):
    if not API_KEY:
        raise ValueError("API Key not configured. Please add it to your .env file.")

    try:
        llm = ChatGoogleGenerativeAI(model=MODEL_NAME, google_api_key=API_KEY, max_retries=0)
        parser = PydanticOutputParser(pydantic_object=VoiceStoryResponse)

        hint = f" The user also typed: {text_hint}" if text_hint else ""
        system_prompt = (
            f"You are a master storyteller. The user recorded a voice message describing a story idea in {language}.{hint} "
            f"First transcribe their spoken idea into 'prompt', then generate a short, engaging story based on it. "
            f"You must respond ONLY with a valid JSON object containing the transcribed prompt, the story, a moral, a summary, "
            f"key points to remember, and 3-4 specific follow-up questions. "
            f"Additionally, ensure the story is suitable for all ages and culturally sensitive. "
            f"{parser.get_format_instructions()}"
        )

        response = llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=[
                {"type": "text", "text": "Listen to the attached audio and follow the instructions."},
                {"type": "media", "mime_type": mime_type, "data": audio_bytes},
            ])
        ])

        content = response.content
        if isinstance(content, list):
            content = content[0].get('text', str(content)) if content else str(content)

        return parser.parse(_strip_code_fences(str(content)))
    except QuotaExceededError:
        raise
    except Exception as e:
        _wrap_error(e, "AI Error")

def generate_image_prompts(story_text, language="English", count=3):
    """Ask the LLM for short scene descriptions to illustrate the story."""
    if not API_KEY:
        return []
    try:
        llm = ChatGoogleGenerativeAI(model=MODEL_NAME, google_api_key=API_KEY, max_retries=0)
        response = llm.invoke([
            ("system", (
                f"You illustrate children's storybooks. Given a story, output ONLY a valid JSON array of {count} "
                f"short image-generation prompts in {language}, each under 20 words, depicting key scenes, characters, "
                f"or settings from the story. No markdown, no commentary."
            )),
            ("human", story_text[:4000])
        ])
        content = response.content
        if isinstance(content, list):
            content = content[0].get('text', str(content)) if content else str(content)
        prompts = json.loads(_strip_code_fences(str(content)))
        if isinstance(prompts, list):
            cleaned = []
            for p in prompts:
                if isinstance(p, dict):
                    p = p.get("prompt") or p.get("text") or p.get("description") or next(iter(p.values()), "")
                s = str(p).strip()
                if s:
                    cleaned.append(s)
            return cleaned[:count]
    except Exception:
        pass
    return []

def get_followup_answer(chat_id, question):
    if not API_KEY:
        raise ValueError("API Key not configured.")

    try:
        with get_db_connection() as conn:
            chat = conn.execute("SELECT story FROM chats WHERE id = ?", (chat_id,)).fetchone()
            messages = conn.execute("SELECT role, content FROM messages WHERE chat_id = ? ORDER BY created_at ASC", (chat_id,)).fetchall()

        llm = ChatGoogleGenerativeAI(model=MODEL_NAME, google_api_key=API_KEY, max_retries=0)

        # Construct context
        context = f"Story: {chat['story']}\n\nConversation history:\n"
        for m in messages:
            context += f"{m['role']}: {m['content']}\n"

        response = llm.invoke([
            ("system", "You are the storyteller. Answer the user's question based on the story provided in the context."),
            ("human", f"{context}\n\nQuestion: {question}")
        ])

        # Handle different response formats from different model versions
        content = response.content
        if isinstance(content, list):
            # Extract text from structured response
            content = content[0].get('text', str(content)) if content else str(content)

        return content
    except QuotaExceededError:
        raise
    except Exception as e:
        _wrap_error(e, "Error getting answer")
