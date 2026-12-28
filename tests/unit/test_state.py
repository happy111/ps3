from backend_lambda.core.identity import Principal
from backend_lambda.flow.service import Flow
from backend_lambda.flow.snapshot import SpaceSnapshot
from backend_lambda.models.space import SpaceRecord
from backend_lambda.models.step import StepStatus
from backend_lambda.schemas.common import Role


def test_initial_space_state():

    space = SpaceRecord(
        space_id="s1",
        name="Diabetes Strategy",
        brand="Brand A",
        created_at="2026-12-28T05:00:00Z",
        created_by="demo-ipst",
        members=["demo-ipst"],
    )

    snapshot = SpaceSnapshot(
        backend=[
            {
                "PK": "SPACE#s1",
                "SK": "META",
                **space.model_dump(),
            }
        ],
        behavior_gap=[],
        five_whys=[],
        red_team=[],
    )

    who = Principal(
        id="demo-ipst",
        name="Demo User",
        role=Role.IPST,
    )

    result = Flow().state(snapshot, who)

    assert result.progress.released == 0
    assert result.progress.total == 4

    assert result.steps[0].status == StepStatus.READY
    assert result.steps[1].status == StepStatus.WAITING
    assert result.steps[0].can_act is True

    assert result.my_task_count == 1