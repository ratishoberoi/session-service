from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.session import Session as SessionModel
from app.repositories import progress_repo
from app.models.manual import Manual
from app.utils.feedback_client import send_feedback


def handle_progress(db: Session, data, background_tasks):

    # 🔒 lock row for concurrency safety
    stmt = (
        select(SessionModel)
        .where(SessionModel.session_id == data.session_id)
        .with_for_update()
    )

    session = db.execute(stmt).scalar_one_or_none()

    if not session:
        raise ValueError("session not found")

    if session.status != "ACTIVE":
        raise ValueError("session closed")

    if session.user_id != data.user_id:
        raise ValueError("user mismatch")

    manual = db.get(Manual, session.manual_id)

    if data.current_step > manual.total_steps:
        raise ValueError("invalid step")

    # ✅ duplicate guard
    if progress_repo.event_exists(
        db,
        data.session_id,
        data.current_step,
        data.step_status
    ):
        return session

    # record event
    progress_repo.create_event(
        db,
        data.session_id,
        data.current_step,
        data.step_status
    )

    # 🎯 increment logic
    if data.step_status == "DONE":
        if data.current_step == session.current_step + 1:
            session.current_step += 1

    db.commit()
    background_tasks.add_task(
        send_feedback,
        {
            "session_id": session.session_id,
            "current_step": session.current_step,
            "manual_id": session.manual_id
        }
    )

    db.refresh(session)

    return session
