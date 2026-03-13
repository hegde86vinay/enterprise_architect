from __future__ import annotations

from pathlib import Path

from agents import ArchitectureAgent, ArchitectureInputs


def collect_multiline_input(label: str) -> str:
    print(f"\nEnter {label}. Type 'END' on a new line when finished.")
    lines: list[str] = []
    while True:
        line = input("> ").strip()
        if line == "END":
            break
        lines.append(line)
    return "\n".join(line for line in lines if line)


def main() -> None:
    project_root = Path(__file__).resolve().parent

    functional_requirements = collect_multiline_input("functional requirements")
    non_functional_requirements = collect_multiline_input(
        "non-functional requirements"
    )
    constraints = collect_multiline_input("constraints")

    agent = ArchitectureAgent(project_root=project_root)
    document = agent.generate_decision_document(
        ArchitectureInputs(
            functional_requirements=functional_requirements,
            non_functional_requirements=non_functional_requirements,
            constraints_and_assumptions=constraints,
        )
    )

    print("\nArchitecture Decision Document\n")
    print(document)


if __name__ == "__main__":
    main()
