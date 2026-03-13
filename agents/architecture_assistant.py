from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from string import Template


@dataclass
class InputBundle:
    functional_requirements: str
    non_functional_requirements: str
    system_constraints: str


class ArchitectureAssistant:
    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root
        self.patterns = self._load_json("patterns/architecture_options.json")
        self.template = Template(
            self._load_text("templates/architecture_decision_document.md")
        )
        self.prompt = self._load_text("prompts/architecture_prompt.md")

    def generate_document(self, bundle: InputBundle) -> str:
        functional_items = self._to_bullets(bundle.functional_requirements)
        nfr_items = self._to_bullets(bundle.non_functional_requirements)
        constraint_items = self._to_bullets(bundle.system_constraints)

        drivers = self._derive_drivers(functional_items, nfr_items, constraint_items)
        options = self._build_options(drivers, constraint_items)
        criteria = self._build_criteria(drivers)
        weighted_scores = self._score_options(options, criteria)
        recommended = max(weighted_scores, key=lambda item: item["total"])

        sections = {
            "problem_summary": self._build_problem_summary(
                functional_items, nfr_items, constraint_items
            ),
            "architecture_drivers": self._render_bullets(drivers),
            "architecture_options": self._render_options(options),
            "decision_matrix": self._render_matrix(criteria, weighted_scores),
            "recommended_architecture": self._render_recommendation(recommended, drivers),
            "risks_tradeoffs": self._render_risks(recommended),
            "prompt_reference": self.prompt.strip(),
        }
        return self.template.safe_substitute(sections)

    def _load_text(self, relative_path: str) -> str:
        return (self.project_root / relative_path).read_text(encoding="utf-8")

    def _load_json(self, relative_path: str) -> dict:
        return json.loads(self._load_text(relative_path))

    def _to_bullets(self, raw_text: str) -> list[str]:
        items = []
        for line in raw_text.splitlines():
            cleaned = line.strip().lstrip("-*0123456789. ").strip()
            if cleaned:
                items.append(cleaned)
        return items or ["No input provided."]

    def _derive_drivers(
        self,
        functional_items: list[str],
        nfr_items: list[str],
        constraint_items: list[str],
    ) -> list[str]:
        keyword_map = {
            "scale": "Scalability under varying demand is a primary driver.",
            "latency": "Low-latency response paths are important for the core workflows.",
            "availability": "High availability and failure isolation are required.",
            "secure": "Security controls and data protection influence architecture choices.",
            "compliance": "Compliance and auditability shape deployment and data boundaries.",
            "cost": "Cost efficiency must be balanced against flexibility and growth.",
            "time": "Delivery speed matters, so implementation complexity should stay controlled.",
            "integrat": "Integration with external or legacy systems is a key driver.",
            "maint": "Maintainability and operational simplicity affect the target design.",
            "reliab": "Reliability and predictable behavior are required across services.",
        }
        source_text = " ".join(functional_items + nfr_items + constraint_items).lower()
        drivers: list[str] = []

        for keyword, driver in keyword_map.items():
            if keyword in source_text and driver not in drivers:
                drivers.append(driver)

        defaults = [
            "Core business capabilities should be delivered with clear module boundaries.",
            "The solution should support future change without forcing a large upfront platform investment.",
            "Operational complexity should remain proportionate to team size and constraints.",
        ]
        for item in defaults:
            if len(drivers) >= 5:
                break
            if item not in drivers:
                drivers.append(item)

        return drivers[:5]

    def _build_options(
        self, drivers: list[str], constraint_items: list[str]
    ) -> list[dict[str, object]]:
        options = []
        constraint_text = " ".join(constraint_items).lower()

        for option in self.patterns["options"]:
            strengths = list(option["strengths"])
            weaknesses = list(option["weaknesses"])

            if "cloud" in constraint_text and option["name"] == "Serverless Event-Driven":
                strengths.append("Aligns well with cloud-managed services constraints.")
            if "small team" in constraint_text and option["name"] == "Modular Monolith":
                strengths.append("Keeps operational load manageable for a small engineering team.")
            if "legacy" in constraint_text and option["name"] == "Layered Microservices":
                strengths.append("Supports progressive decomposition around legacy integration seams.")

            options.append(
                {
                    "name": option["name"],
                    "summary": option["summary"],
                    "strengths": strengths[:4],
                    "weaknesses": weaknesses[:3],
                    "base_scores": option["scores"],
                    "fit_note": self._fit_note(option["name"], drivers),
                    "risks": option["risks"],
                }
            )
        return options

    def _fit_note(self, option_name: str, drivers: list[str]) -> str:
        driver_text = " ".join(drivers).lower()
        if option_name == "Modular Monolith":
            if "delivery speed" in driver_text or "operational complexity" in driver_text:
                return "Best when fast delivery and low platform overhead matter most."
            return "Suitable when domain boundaries are still evolving."
        if option_name == "Layered Microservices":
            if "integration" in driver_text or "availability" in driver_text:
                return "Useful when independent scaling and service isolation are important."
            return "Appropriate for large domains with strong service ownership."
        if "cost" in driver_text:
            return "Strong fit for bursty workloads where managed services reduce idle cost."
        return "Useful when asynchronous workflows and elastic scaling dominate."

    def _build_criteria(self, drivers: list[str]) -> list[dict[str, object]]:
        criteria = [
            {"name": "Delivery speed", "weight": 0.25},
            {"name": "Scalability", "weight": 0.20},
            {"name": "Operational simplicity", "weight": 0.20},
            {"name": "Cost efficiency", "weight": 0.15},
            {"name": "Security and compliance", "weight": 0.20},
        ]
        text = " ".join(drivers).lower()
        if "scalability" in text:
            criteria[1]["weight"] = 0.25
            criteria[0]["weight"] = 0.20
        if "cost efficiency" in text:
            criteria[3]["weight"] = 0.20
            criteria[4]["weight"] = 0.15
        if "security" in text or "compliance" in text:
            criteria[4]["weight"] = 0.25
            criteria[3]["weight"] = 0.10

        total = sum(item["weight"] for item in criteria)
        for item in criteria:
            item["weight"] = round(item["weight"] / total, 2)
        return criteria

    def _score_options(
        self, options: list[dict[str, object]], criteria: list[dict[str, object]]
    ) -> list[dict[str, object]]:
        score_key_map = {
            "Delivery speed": "delivery_speed",
            "Scalability": "scalability",
            "Operational simplicity": "operational_simplicity",
            "Cost efficiency": "cost_efficiency",
            "Security and compliance": "security_compliance",
        }
        weighted_scores = []
        for option in options:
            base_scores = option["base_scores"]
            criterion_scores = []
            total = 0.0
            for criterion in criteria:
                score = base_scores[score_key_map[criterion["name"]]]
                weighted = score * criterion["weight"]
                total += weighted
                criterion_scores.append(
                    {
                        "name": criterion["name"],
                        "weight": criterion["weight"],
                        "score": score,
                        "weighted": round(weighted, 2),
                    }
                )
            weighted_scores.append(
                {
                    "name": option["name"],
                    "summary": option["summary"],
                    "fit_note": option["fit_note"],
                    "criterion_scores": criterion_scores,
                    "total": round(total, 2),
                    "risks": option["risks"],
                }
            )
        return sorted(weighted_scores, key=lambda item: item["total"], reverse=True)

    def _build_problem_summary(
        self,
        functional_items: list[str],
        nfr_items: list[str],
        constraint_items: list[str],
    ) -> str:
        summary = [
            "The system must satisfy the following functional goals:",
            self._render_bullets(functional_items),
            "\nThe architecture also needs to satisfy these non-functional expectations:",
            self._render_bullets(nfr_items),
            "\nThe solution is bounded by these constraints:",
            self._render_bullets(constraint_items),
        ]
        return "\n".join(summary)

    def _render_bullets(self, items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items)

    def _render_options(self, options: list[dict[str, object]]) -> str:
        blocks = []
        for index, option in enumerate(options, start=1):
            strengths = "; ".join(option["strengths"])
            weaknesses = "; ".join(option["weaknesses"])
            blocks.append(
                "\n".join(
                    [
                        f"### Option {index}: {option['name']}",
                        option["summary"],
                        f"- Strengths: {strengths}",
                        f"- Weaknesses: {weaknesses}",
                        f"- Fit: {option['fit_note']}",
                    ]
                )
            )
        return "\n\n".join(blocks)

    def _render_matrix(
        self, criteria: list[dict[str, object]], weighted_scores: list[dict[str, object]]
    ) -> str:
        headers = ["Option"] + [
            f"{criterion['name']} ({criterion['weight']})" for criterion in criteria
        ] + ["Total"]
        rows = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]

        for option in weighted_scores:
            score_map = {item["name"]: item["score"] for item in option["criterion_scores"]}
            row = [option["name"]] + [str(score_map[criterion["name"]]) for criterion in criteria]
            row.append(str(option["total"]))
            rows.append("| " + " | ".join(row) + " |")

        return "\n".join(rows)

    def _render_recommendation(
        self, recommended: dict[str, object], drivers: list[str]
    ) -> str:
        rationale = [
            f"Recommended option: **{recommended['name']}**",
            recommended["summary"],
            "",
            "Why this option wins:",
            f"- Highest weighted score in the decision matrix: {recommended['total']}",
            f"- Best aligned with the main drivers: {', '.join(self._short_driver_names(drivers))}.",
            f"- Fit assessment: {recommended['fit_note']}",
        ]
        return "\n".join(rationale)

    def _render_risks(self, recommended: dict[str, object]) -> str:
        risks = [f"- {risk}" for risk in recommended["risks"]]
        tradeoffs = [
            "- Gains in one area come with cost elsewhere; the team should revisit the decision after the first major release.",
            "- If constraints or traffic patterns change materially, the decision matrix should be rescored rather than treated as permanent.",
        ]
        return "\n".join(risks + tradeoffs)

    def _short_driver_names(self, drivers: list[str]) -> list[str]:
        label_map = {
            "low-latency": "low latency",
            "high availability": "high availability",
            "security": "security",
            "compliance": "compliance",
            "cost efficiency": "cost efficiency",
            "delivery speed": "delivery speed",
            "integration": "integration",
            "maintainability": "maintainability",
            "operational complexity": "operational simplicity",
            "module boundaries": "clear module boundaries",
            "future change": "adaptability",
            "scalability": "scalability",
        }
        short_names = []
        for driver in drivers:
            lowered = driver.lower()
            matched = next(
                (label for phrase, label in label_map.items() if phrase in lowered),
                None,
            )
            if matched:
                short_names.append(matched)
        return short_names[:3]
