from unittest.mock import Mock

import pytest

from backend_lambda.core.identity import Principal
from backend_lambda.models.space import SpaceRecord
from backend_lambda.repository.spaces import SpaceRepository
from backend_lambda.schemas.common import Role
from backend_lambda.services.spaces import SpaceService


@pytest.fixture
def principal() -> Principal:

    return Principal(
        id="demo-ipst",
        name="Demo User",
        role=Role.IPST,
    )


def test_list_spaces(principal: Principal):

    repository = Mock(spec=SpaceRepository)

    repository.list_spaces.return_value = [
        SpaceRecord(
            space_id="s1",
            name="Diabetes Strategy",
            brand="Brand A",
            created_at="2026-12-27T05:00:00+00:00",
            created_by="demo-ipst",
            members=["demo-ipst"],
        )
    ]

    service = SpaceService(repository)
    result = service.list_spaces(principal)

    assert len(result.spaces) == 1
    assert result.spaces[0].space_id == "s1"

    repository.list_spaces.assert_called_once_with(
        user_id="demo-ipst"
    )


def test_empty_spaces(principal: Principal):

    repository = Mock(spec=SpaceRepository)
    repository.list_spaces.return_value = []

    service = SpaceService(repository)
    result = service.list_spaces(principal)

    assert result.spaces == []


def test_unauthorized_space(principal: Principal):

    repository = Mock(spec=SpaceRepository)

    repository.list_spaces.return_value = [
        SpaceRecord(
            space_id="s2",
            name="Restricted Space",
            brand="Brand B",
            created_at="2026-12-27T05:00:00+00:00",
            created_by="other-user",
            members=["other-user"],
        )
    ]

    service = SpaceService(repository)
    result = service.list_spaces(principal)

    assert result.spaces == []