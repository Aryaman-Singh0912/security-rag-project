from typing import Literal
from pydantic import BaseModel, Field

class Finding(BaseModel):
    card_id: str = Field(description="The id of the knowledge-base card that supports this finding, copied exactly from the cards provided.")

    name: str = Field(description="Short readable name of the weakness.")

    severity: Literal["Critical", "High", "Medium", "Low"] = Field(description="How serious the problem is in this specific code.")

    line_number: int = Field(description="The line number where the problem is, using the numbers shown in the code.")

    line_text: str = Field(description="The exact text of that line, copied from the code.")

    explanation: str = Field(description="One or two plain-English sentences on why this is dangerous.")

    fix: str = Field(description="A concrete suggestion for fixing it.")

class ReviewSchema(BaseModel):
    findings: list[Finding] = Field(description="All real security problems found in the code. Use an empty list if the code has no problem that matches the provided cards.")
