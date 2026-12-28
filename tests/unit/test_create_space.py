from unittest.mock import Mock

import pytest

from backend_lambda.core.exceptions import FlowError
from backend_lambda.core.identity import Principal
from backend_lambda.repository.spaces import SpaceRepository
from backend_lambda.repository.memory import EmptySpaceRepository
from backend_lambda.schemas.common import Role
from backend_lambda.schemas.spaces import NewSpace
from backend_lambda.services.spaces import SpaceService


def test_create_space_success():

    repository = Mock(spec=SpaceRepository)
    repository.create.side_effect = lambda record: record

    service = SpaceService(repository)

    principal = Principal(
        id="demo-ipst",
        name="Demo User",
        role=Role.IPST,
    )

    payload = NewSpace(
        name="Diabetes Strategy",
        brand="Brand A",
    )

    result = service.create_space(payload, principal)

    assert result.name == "Diabetes Strategy"
    assert result.created_by == "demo-ipst"
    assert result.members == ["demo-ipst"]
    assert result.space_id

    repository.create.assert_called_once()


def test_create_space_forbidden():

    repository = Mock(spec=SpaceRepository)

    service = SpaceService(repository)

    principal = Principal(
        id="demo-insights",
        name="Demo User",
        role=Role.INSIGHTS,
    )

    payload = NewSpace(
        name="Test Space",
        brand="Brand A",
    )

    with pytest.raises(FlowError) as exc:

        service.create_space(payload, principal)

    assert exc.value.status_code == 403

    repository.create.assert_not_called()


def test_create_space_without_database():

    service = SpaceService(EmptySpaceRepository())

    principal = Principal(
        id="demo-ipst",
        name="Demo User",
        role=Role.IPST,
    )

    payload = NewSpace(
        name="Test Space",
        brand="Brand A",
    )

    with pytest.raises(FlowError) as exc:

        service.create_space(payload, principal)

    assert exc.value.status_code == 503