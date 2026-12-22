import logging
import time
from datetime import (
    datetime,
    timedelta
)
from zoneinfo import ZoneInfo

from database import (
    insert_many,
    day_already_loaded
)
from models import DcimRated
from dcim.dcim import run_dcim
from dcim.utils import to_dcim_models

logger = logging.getLogger(__name__)
PH_TZ = ZoneInfo("Asia/Manila")


def next_midnight_ph(now: datetime) -> datetime:
    tomorrow = now.date() + timedelta(days=1)
    return datetime.combine(tomorrow, datetime.min.time(), tzinfo=PH_TZ)


def run_daily_watcher(on_trigger):
    while True:
        target = next_midnight_ph(datetime.now(PH_TZ))
        logger.info("Next run at %s", target)
        while True:
            remaining = (target - datetime.now(PH_TZ)).total_seconds()
            if remaining <= 0:
                break
            time.sleep(min(remaining, 60))
        try:
            on_trigger(datetime.now(PH_TZ))
        except Exception:
            # Keep the watcher alive even if DCIM or the DB is down
            logger.exception("Job failed")


def my_task(now: datetime | None = None) -> None:
    """Load yesterday's DCIM PDU readings into the DB.

    Raises on failure, so a one-off run exits with code 1.
    """
    now = now or datetime.now(PH_TZ)
    day = (now - timedelta(days=1)).date()  # at 12 AM we report yesterday

    if day_already_loaded(day):
        logger.info("%s: already loaded, skipping", day)
        return

    logger.info("%s: fetching from DCIM", day)
    results = run_dcim()
    if not results:
        logger.warning("%s: no PDU data returned", day)
        return

    records = to_dcim_models(results, DcimRated, day)  # list[DcimRated]
    count = insert_many(records)
    logger.info("%s: inserted %d rows", day, count)
