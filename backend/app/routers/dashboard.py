from fastapi import APIRouter, Depends

from ..core.db import get_db
from .deps import get_current_user_email

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
def dashboard(user: str = Depends(get_current_user_email)):
    """FYP-29: dashboard of fields, observations and severity counts."""
    db = get_db()
    total_fields = db.fields.count_documents({"owner": user})
    total_observations = db.observations.count_documents({"owner": user})

    severity_counts: dict[str, int] = {}
    for obs in db.observations.find({"owner": user}, {"severity": 1}):
        severity_counts[obs["severity"]] = severity_counts.get(obs["severity"], 0) + 1

    return {
        "total_fields": total_fields,
        "total_observations": total_observations,
        "severity_counts": severity_counts,
    }
