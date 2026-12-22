import logging
import time

from dcim.utils import (
    BASE_URL,
    DEVICES_API,
    DEVICE_ATTRIBUTE_API,
    BASIC_AUTH,
    DCIM_HEADER,
    common_request,
    extract_device_ids,
    print_progress,
    print_summary,
)

logger = logging.getLogger(__name__)


# =========================================================
# DEVICE LIST  (rest/devices/list)
# =========================================================
def get_devices() -> list[dict]:
    """Retrieve all devices from DCIM."""
    return common_request(
        BASE_URL,
        DEVICES_API,
        BASIC_AUTH,
        DCIM_HEADER,
    ) or []


# =========================================================
# DEVICE PROPS  (rest/devices/ins/props)
# =========================================================
def get_device_attributes(device_id: str, type_id: int = 1) -> list[dict]:
    """Retrieve props for a single device, by its uuid."""
    return common_request(
        BASE_URL,
        DEVICE_ATTRIBUTE_API,
        BASIC_AUTH,
        DCIM_HEADER,
        {
            "id": device_id,
            "type_id": type_id,
        },
    ) or []


# =========================================================
# FULL PULL
# =========================================================
def run_dcim() -> list[tuple[str, list[dict]]]:
    """Pull props for every PDU - Rackmount device.

    Returns [(uuid, props), ...].
    """
    devices = get_devices()
    device_ids = extract_device_ids(devices)[:10]
    total = len(device_ids)
    logger.info("Devices returned: %d | PDU - Rackmount: %d", len(devices), total)

    results = []
    start = time.perf_counter()

    for index, device_id in enumerate(device_ids, start=1):
        results.append((device_id, get_device_attributes(device_id)))
        print_progress(index, total, start)

    print_summary(total, start)

    return results
