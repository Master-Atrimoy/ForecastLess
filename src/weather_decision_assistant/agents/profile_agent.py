from __future__ import annotations
from weather_decision_assistant.schemas.config import PolicyConfig
from weather_decision_assistant.schemas.domain import AlertRequest, AudienceProfile


class ProfileAgent:
    def __init__(self, policy: PolicyConfig) -> None:
        self.policy = policy

    def run(self, request: AlertRequest) -> AudienceProfile:
        scenario_profile = self.policy.scenario_profiles[request.scenario]
        audience_rule = self.policy.audience_rules[request.audience]
        return AudienceProfile(
            scenario=request.scenario,
            audience=request.audience,
            title=str(scenario_profile["title"]),
            concerns=[str(x) for x in audience_rule["concerns"]],
            thresholds={k: float(v) for k, v in audience_rule["thresholds"].items()},
            action_text={k: str(v) for k, v in audience_rule["action_text"].items()},
        )
