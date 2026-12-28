from backend_lambda.models.step import (
    StepDefinition,
    StepKind,
)
from backend_lambda.schemas.common import Role


PILOT_STEPS = (
    StepDefinition(
        key="sog",
        name="Sources of Growth",
        kind=StepKind.HUMAN,
        owner=Role.IPST,
    ),

    StepDefinition(
        key="gaps",
        name="Behavior Gap Analysis",
        kind=StepKind.AGENT,
        owner=Role.INSIGHTS,
        requires=["sog"],
        decider=Role.INSIGHTS,
    ),

    StepDefinition(
        key="whys",
        name="5 Whys Analysis",
        kind=StepKind.AGENT,
        owner=Role.INSIGHTS,
        requires=["gaps"],
    ),

    StepDefinition(
        key="branch",
        name="Branch Selection",
        kind=StepKind.CHOICE,
        owner=Role.IPST,
        requires=["whys"],
        decider=Role.IPST,
    ),
)