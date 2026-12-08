from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.models import Repository
from app.schemas.metrics import RepositoryMetrics
from app.services.metrics import get_repository_metrics

router = APIRouter(prefix="/api/repositories", tags=["repositories"])


@router.get("/{repository_gh_id}/metrics", response_model=RepositoryMetrics)
def get_metrics(
    repository_gh_id: int, session: Annotated[Session, Depends(get_session)]
) -> RepositoryMetrics:
    repository = session.get(Repository, repository_gh_id)

    if repository is None:
        raise HTTPException(status_code=404, detail="Repository not found")

    return get_repository_metrics(session, repository_gh_id, datetime.now(UTC))
