from typing import Any

from backend_lambda.core.exceptions import FlowError
from backend_lambda.core.identity import Principal

from backend_lambda.flow.definitions import PILOT_STEPS
from backend_lambda.flow.snapshot import SpaceSnapshot
from backend_lambda.models.space import SpaceRecord

from backend_lambda.models.step import (
    StepDefinition,
    StepKind,
    StepStatus,
)

from backend_lambda.schemas.spaces import Space

from backend_lambda.schemas.state import (
    PilotState,
    Progress,
    StepView,
    TaskView,
)

from backend_lambda.services.users import get_user_view


class Flow:

    def get_released_steps(
        self,
        snapshot: SpaceSnapshot,
    ) -> set[str]:

        return {
            item["step"]
            for item in snapshot.backend
            if str(item.get("SK", "")).startswith("RELEASE#")
            and isinstance(item.get("step"), str)
        }

    def get_step_status(
        self,
        step: StepDefinition,
        snapshot: SpaceSnapshot,
        released: set[str],
    ) -> StepStatus:

        if step.key in released:
            return StepStatus.RELEASED

        if any(
            required not in released
            for required in step.requires
        ):
            return StepStatus.WAITING

        if step.key == "sog":

            if any(
                str(item.get("SK", "")).startswith("BLOCK#sog#")
                for item in snapshot.backend
            ):
                return StepStatus.IN_PROGRESS

        agent_records: list[dict[str, Any]] = []

        if step.key == "gaps":
            agent_records = snapshot.behavior_gap

        elif step.key == "whys":
            agent_records = snapshot.five_whys

        if any(
            str(item.get("SK", "")).startswith("JOB#")
            and item.get("status") == "running"
            for item in agent_records
        ):
            return StepStatus.IN_PROGRESS

        if any(
            str(item.get("SK", "")).startswith("REV#")
            for item in agent_records
        ):

            if step.decider is not None:
                return StepStatus.AT_GATE

            return StepStatus.IN_PROGRESS

        return StepStatus.READY

    def state(
        self,
        snapshot: SpaceSnapshot,
        who: Principal,
    ) -> PilotState:

        metadata = next(
            (
                item
                for item in snapshot.backend
                if item.get("SK") == "META"
            ),
            None,
        )

        if metadata is None:
            raise FlowError(404, "Space not found")

        record = SpaceRecord.model_validate(metadata)

        if who.id not in record.members:
            raise FlowError(
                403,
                "You are not a member of this space",
            )

        released = self.get_released_steps(snapshot)

        steps: list[StepView] = []
        tasks: list[TaskView] = []

        for step in PILOT_STEPS:

            status = self.get_step_status(
                step,
                snapshot,
                released,
            )

            needs_action = (
                status == StepStatus.READY
                and step.kind != StepKind.CHOICE
            )

            needs_decision = (
                step.decider is not None
                and (
                    status == StepStatus.AT_GATE
                    or (
                        step.kind == StepKind.CHOICE
                        and status == StepStatus.READY
                    )
                )
            )

            steps.append(
                StepView(
                    key=step.key,
                    name=step.name,
                    kind=step.kind,
                    owner=step.owner,
                    status=status,
                    waiting_on=[
                        required
                        for required in step.requires
                        if required not in released
                    ],
                    can_act=(
                        needs_action
                        and who.role == step.owner
                    ),
                    can_decide=(
                        needs_decision
                        and who.role == step.decider
                    ),
                )
            )

            if needs_action:

                tasks.append(
                    TaskView(
                        step=step.key,
                        title=f"Work on {step.name}",
                        role=step.owner,
                        kind="act",
                        mine=who.role == step.owner,
                    )
                )

            elif needs_decision and step.decider is not None:

                tasks.append(
                    TaskView(
                        step=step.key,
                        title=f"Decide: {step.name}",
                        role=step.decider,
                        kind="decide",
                        mine=who.role == step.decider,
                    )
                )

        my_tasks = [task for task in tasks if task.mine]

        return PilotState(
            space=Space.model_validate(record.model_dump()),
            me=get_user_view(who),
            progress=Progress(
                released=sum(
                    step.status == StepStatus.RELEASED
                    for step in steps
                ),
                total=len(steps),
            ),
            steps=steps,
            tasks=tasks,
            my_task_count=len(my_tasks),
            next=(
                my_tasks[0].title
                if my_tasks
                else "No available task"
            ),
        )