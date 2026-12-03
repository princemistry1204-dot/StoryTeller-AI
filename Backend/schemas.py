from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str
    email: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    role: str
    language: str

class StoryResponse(BaseModel):
    story: str = Field(description="The full text of the generated story")
    moral: str = Field(description="A short 1-2 line moral of the story")
    summary: str = Field(description="A brief summary of the story")
    key_points: List[str] = Field(description="A few very important points to remember from the story")
    follow_up_questions: List[str] = Field(description="3-4 specific follow-up questions about the story")

class VoiceStoryResponse(StoryResponse):
    prompt: str = Field(description="Transcription of the user's spoken story idea")

class StoryCreate(BaseModel):
    prompt: str
    language: str = "English"
    user_id: int

class Story(BaseModel):
    id: int
    title: str
    story: str
    moral: str
    created_at: datetime

class ChatRequest(BaseModel):
    question: str
    user_id: int

class ChatResponse(BaseModel):
    answer: str
