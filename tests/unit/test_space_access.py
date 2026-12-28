from unittest.mock import Mock

import pytest

from backend_lambda.core.exceptions import FlowError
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


def test_space_not_found(principal):

    repository = Mock(spec=SpaceRepository)
    repository.get_meta.return_value = None

    service = SpaceService(repository)

    with pytest.raises(FlowError) as exc:
        service.require_space("s1", principal)

    assert exc.value.status_code == 404


def test_space_access_denied(principal):

    repository = Mock(spec=SpaceRepository)

    repository.get_meta.return_value = SpaceRecord(
        space_id="s1",
        name="Test Space",
        brand="Brand A",
        created_at="2026-12-27T05:00:00+00:00",
        created_by="another-user",
        members=["another-user"],
    )

    service = SpaceService(repository)

    with pytest.raises(FlowError) as exc:
        service.require_space("s1", principal)

    assert exc.value.status_code == 403


def test_space_access_granted(principal):

    repository = Mock(spec=SpaceRepository)

    repository.get_meta.return_value = SpaceRecord(
        space_id="s1",
        name="Test Space",
        brand="Brand A",
        created_at="2026-12-27T05:00:00+00:00",
        created_by="demo-ipst",
        members=["demo-ipst"],
    )

    service = SpaceService(repository)

    result = service.require_space("s1", principal)

    assert result.space_id == "s1"