from datetime import timedelta

import pytest

from app.services import metrics
from app.services.metrics import get_repository_metrics
from tests.factories import NOW, add_issue, add_repository


def test_get_repository_metrics_computes_median_and_counts(db_session, monkeypatch):
    monkeypatch.setattr(metrics, "MIN_SAMPLE_SIZE", 1)

    add_repository(db_session)

    created_at = NOW - timedelta(days=10)

    add_issue(db_session, 1, created_at, response_at=created_at + timedelta(hours=1))
    add_issue(db_session, 2, created_at, response_at=created_at + timedelta(hours=3))
    add_issue(db_session, 3, created_at)

    db_session.flush()

    result = get_repository_metrics(db_session, 1, NOW)

    assert result.median_response_hours == 2.0
    assert result.responded_count == 2
    assert result.sample_size == 3


def test_get_repository_metrics_excludes_maintainer_and_old_issues(db_session, monkeypatch):
    monkeypatch.setattr(metrics, "MIN_SAMPLE_SIZE", 1)

    add_repository(db_session)

    old_created_at = NOW - timedelta(days=100)
    recent_created_at = NOW - timedelta(days=10)

    add_issue(db_session, 1, recent_created_at, response_at=recent_created_at + timedelta(hours=1))
    add_issue(
        db_session,
        2,
        recent_created_at,
        response_at=recent_created_at + timedelta(hours=1),
        author_association="OWNER",
    )
    add_issue(db_session, 3, old_created_at, response_at=old_created_at + timedelta(hours=1))

    db_session.flush()

    result = get_repository_metrics(db_session, 1, NOW)

    assert result.sample_size == 1
    assert result.responded_count == 1


def test_get_repository_metrics_computes_pickup_rate(db_session, monkeypatch):
    monkeypatch.setattr(metrics, "MIN_SAMPLE_SIZE", 1)

    add_repository(db_session)

    old_created_at = NOW - timedelta(days=60)
    recent_created_at = NOW - timedelta(days=5)

    add_issue(db_session, 1, old_created_at, response_at=old_created_at + timedelta(days=2))
    add_issue(db_session, 2, old_created_at, response_at=old_created_at + timedelta(days=40))
    add_issue(db_session, 3, old_created_at)
    add_issue(db_session, 4, recent_created_at)

    db_session.flush()

    result = get_repository_metrics(db_session, 1, NOW)

    assert result.pickup_sample_size == 3
    assert result.pickup_rate == pytest.approx(1 / 3)
    assert result.sample_size == 4


def test_get_repository_metrics_returns_none_below_min_sample(db_session):
    add_repository(db_session)

    created_at = NOW - timedelta(days=60)

    add_issue(db_session, 1, created_at, response_at=created_at + timedelta(hours=1))
    add_issue(db_session, 2, created_at, response_at=created_at + timedelta(hours=1))

    db_session.flush()

    result = get_repository_metrics(db_session, 1, NOW)

    assert result.median_response_hours is None
    assert result.pickup_rate is None
    assert result.responded_count == 2
    assert result.pickup_sample_size == 2


def test_get_repository_metrics_returns_median_at_min_sample(db_session):
    add_repository(db_session)

    created_at = NOW - timedelta(days=60)

    for gh_id in range(1, metrics.MIN_SAMPLE_SIZE + 1):
        add_issue(db_session, gh_id, created_at, response_at=created_at + timedelta(hours=1))

    db_session.flush()

    result = get_repository_metrics(db_session, 1, NOW)

    assert result.median_response_hours == 1.0
    assert result.pickup_rate == 1.0
