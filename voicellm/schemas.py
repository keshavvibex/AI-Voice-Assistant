
from pydantic import BaseModel, Field

class AssistantResponse(BaseModel):
    intent: str = Field(
        description="The user's main intent"
    )

    message: str = Field(
        description="The original user request"
    )

    response: str = Field(
        description="A concise conversational response"
    )

    entities: dict[str, str] = Field(
        default_factory=dict,
        description="Important extracted information"
    )
