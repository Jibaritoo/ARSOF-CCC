"""Slice 0 -- sequencing the seven agents with locked upstream inputs.

Implements ADR-002: each agent generates once its dependencies are
locked, and regenerating an earlier agent CLEARS everything downstream
rather than patching it in place. The clearing is returned to the caller
so it can be shown -- silently discarding a student's downstream work
would be worse than refusing outright.
"""

from __future__ import annotations

from typing import Callable, Dict, List, Sequence

from .models import OPORDSection

# Dependency order from agent-design.md. Rubric Compliance deliberately
# does not gate assembly (it flags to the student), so it depends on the
# content agents but nothing depends on it.
AGENT_ORDER: List[str] = [
    "task_organization",
    "general_situation",
    "threat_assessment",
    "blue_plan",
    "warning_order",
    "rubric_compliance",
    "final_assembly",
]

DEPENDENCIES: Dict[str, List[str]] = {
    "task_organization": [],
    "general_situation": ["task_organization"],
    "threat_assessment": ["general_situation"],
    "blue_plan": ["general_situation", "threat_assessment"],
    "warning_order": ["general_situation", "threat_assessment", "blue_plan"],
    "rubric_compliance": ["blue_plan"],
    "final_assembly": ["blue_plan"],
}


class AgentNotReadyError(RuntimeError):
    """Raised when an agent runs before its dependencies are locked."""


class Pipeline:
    def __init__(self):
        self._output: Dict[str, List[OPORDSection]] = {}

    def is_locked(self, agent: str) -> bool:
        return agent in self._output

    def output(self, agent: str) -> List[OPORDSection]:
        return list(self._output.get(agent, []))

    def all_sections(self) -> List[OPORDSection]:
        return [s for a in AGENT_ORDER for s in self._output.get(a, [])]

    def run(self, agent: str, produce: Callable[[], Sequence[OPORDSection]]) -> List[OPORDSection]:
        self._require_known(agent)
        missing = [d for d in DEPENDENCIES[agent] if not self.is_locked(d)]
        if missing:
            raise AgentNotReadyError(
                f"'{agent}' cannot run: {', '.join(missing)} not locked yet. "
                f"Agents run in order: {' -> '.join(AGENT_ORDER)}."
            )
        sections = list(produce())
        self._output[agent] = sections
        return sections

    def regenerate(self, agent: str, produce: Callable[[], Sequence[OPORDSection]]) -> List[str]:
        """Re-run an already-locked agent, clearing everything downstream.

        Returns the agents whose output was discarded, so a caller can
        tell the user what they are about to lose rather than having it
        vanish.
        """
        self._require_known(agent)
        cleared = [a for a in self._downstream_of(agent) if self.is_locked(a)]
        for a in cleared:
            del self._output[a]
        self._output.pop(agent, None)
        self.run(agent, produce)
        return cleared

    def _downstream_of(self, agent: str) -> List[str]:
        start = AGENT_ORDER.index(agent)
        return AGENT_ORDER[start + 1:]

    def _require_known(self, agent: str) -> None:
        if agent not in DEPENDENCIES:
            raise ValueError(f"'{agent}' is not a pipeline agent. Known: {', '.join(AGENT_ORDER)}")
