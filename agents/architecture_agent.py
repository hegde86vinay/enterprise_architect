from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from openai import OpenAI


@dataclass
class ArchitectureInputs:
    functional_requirements: str
    non_functional_requirements: str
    constraints_and_assumptions: str


class ArchitectureAgent:
    def __init__(
        self,
        project_root: Path,
        *,
        model: str = "gpt-4.1",
        client: OpenAI | None = None,
    ) -> None:
        self.project_root = project_root
        self.model = model
        self.client = client or OpenAI()
        self.prompt = self._load_text("prompts/architecture_prompt.md")

    def generate_decision_document(self, inputs: ArchitectureInputs) -> str:
        prompt = self._build_prompt(inputs)
        response = self.client.responses.create(
            model=self.model,
            input=prompt,
        )
        return response.output_text.strip()

    def _build_prompt(self, inputs: ArchitectureInputs) -> str:
        return "\n\n".join(
            [
                self.prompt.strip(),
                "## User Inputs",
                "Functional Requirements:",
                inputs.functional_requirements.strip() or "No functional requirements provided.",
                "",
                "Non-Functional Requirements:",
                inputs.non_functional_requirements.strip()
                or "No non-functional requirements provided.",
                "",
                "Constraints and Assumptions:",
                inputs.constraints_and_assumptions.strip()
                or "No constraints or assumptions provided.",
            ]
        )

    def _load_text(self, relative_path: str) -> str:
        return (self.project_root / relative_path).read_text(encoding="utf-8")
