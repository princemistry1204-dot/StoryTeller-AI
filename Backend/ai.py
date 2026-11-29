import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import PydanticOutputParser
from schemas import StoryResponse
from database import get_db_connection

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

def generate_story(prompt, language="English"):
    if not API_KEY:
        raise ValueError("API Key not configured. Please add it to your .env file.")

    try:
        # Initialize LLM
        llm = ChatGoogleGenerativeAI(model="gemini-3.8-flash", google_api_key=API_KEY)
        parser = PydanticOutputParser(pydantic_object=StoryResponse)

        system_prompt = (
            f"You are a master storyteller. Generate a short, engaging story in {language} based on the user's prompt. "
            f"You must respond ONLY with a valid JSON object containing the story, a moral, and 3-4 specific follow-up questions. "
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

        return parser.parse(content)
    except Exception as e:
        raise RuntimeError(f"AI Error: {str(e)}")

def get_followup_answer(chat_id, question):
    if not API_KEY:
        raise ValueError("API Key not configured.")

    try:
        with get_db_connection() as conn:
            chat = conn.execute("SELECT story FROM chats WHERE id = ?", (chat_id,)).fetchone()
            messages = conn.execute("SELECT role, content FROM messages WHERE chat_id = ? ORDER BY created_at ASC", (chat_id,)).fetchall()

        llm = ChatGoogleGenerativeAI(model="gemini-3.8-flash", google_api_key=API_KEY)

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
    except Exception as e:
        raise RuntimeError(f"Error getting answer: {str(e)}")
