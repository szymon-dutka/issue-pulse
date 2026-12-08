from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models import Issue, Repository

NOW = datetime(2026, 6, 1, tzinfo=UTC)


def add_repository(session: Session) -> None:
    session.add(
        Repository(
            repository_gh_id=1,
            full_name="o/r1",
            html_url="https://github.com/o/r1",
            stargazers_count=0,
            forks_count=0,
            open_issues_count=0,
            has_issues=True,
            archived=False,
            pushed_at=NOW,
            created_at=NOW,
            repository_synced_at=NOW,
        )
    )

    session.flush()


def add_issue(
    session: Session,
    gh_id: int,
    created_at: datetime,
    *,
    response_at: datetime | None = None,
    author_association: str = "NONE",
) -> None:
    session.add(
        Issue(
            issue_gh_id=gh_id,
            repository_gh_id=1,
            issue_number=gh_id,
            title="Issue",
            html_url=f"https://github.com/o/r1/issues/{gh_id}",
            state="open",
            comments_count=0,
            author_association=author_association,
            author_type="User",
            has_assignee=False,
            labels=[],
            created_at=created_at,
            updated_at=created_at,
            first_maintainer_response_at=response_at,
        )
    )
