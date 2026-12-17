from pydantic import BaseModel, Field


class RoomIn(BaseModel):
    name: str = Field(min_length=2, max_length=30, pattern=r"^[a-z0-9\-]+$")


class Room(BaseModel):
    id: int
    name: str
    created_at: str


class MessageIn(BaseModel):
    sender: str = Field(min_length=1, max_length=40)
    body: str = Field(min_length=1, max_length=1000)


class Message(BaseModel):
    id: int
    room_id: int
    sender: str
    body: str
    sent_at: str
