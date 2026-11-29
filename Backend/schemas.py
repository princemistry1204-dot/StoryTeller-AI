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
    follow_up_questions: List[str] = Field(description="3-4 specific follow-up questions about the story")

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
