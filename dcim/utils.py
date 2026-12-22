import os
import re
import time
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable, Iterator, Optional

import requests
import urllib3
from dotenv import load_dotenv
from requests.auth import AuthBase, HTTPBasicAuth

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# .env is in the project root (one level above this folder)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


# =========================================================
# CONFIG
# =========================================================
BASE_URL = os.environ["BASE_URL"]
DEVICES_API = os.environ["DEVICES_LIST"]
DEVICE_ATTRIBUTE_API = os.environ["DEVICE_ATTRIBUTE_URL"]

BASIC_AUTH = HTTPBasicAuth(
    os.environ["DCIM_USERNAME"],
    os.environ["DCIM_PASSWORD"],
)

DCIM_HEADER = {
    "Content-Type": "application/json"
}

PDU_TYPE = "PDU - Rackmount"
DEFAULT_SITE = "UNKNOWN"

# "2.32A" -> ("2.32", "A"), "0.55kVA" -> ("0.55", "kVA")
_NUMBER_UNIT = re.compile(r"^\s*(-?[\d,]*\.?\d+)\s*([^\d\s]*)\s*$")


# =========================================================
# COMMON REQUEST
# =========================================================
def common_request(
    base_url: str,
    api: str,
    authentication: AuthBase,
    url_header: dict[str, str],
    parameters: Optional[dict] = None,
) -> Optional[list]:
    """DCIM API GET request. Returns `data` (list) or `data.list`."""
    response = requests.get(
        url=f"{base_url}{api}",
        auth=authentication,
        headers=url_header,
        params=parameters,
        verify=False,
    )
    response.raise_for_status()

    data = response.json().get("data")

    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("list")
    return None


# =========================================================
# DATA HELPERS
# =========================================================
def extract_device_ids(
    devices: Iterable[dict],
    device_type: str = PDU_TYPE,
) -> list[str]:
    """Pull uuids only for devices of the given type."""
    return [
        device.get("uuid")
        for device in devices
        if device.get("type") == device_type and device.get("uuid")
    ]


def props_to_dict(props: Optional[list[dict]]) -> dict:
    """[{name, value}, ...]  ->  {name: value}"""
    return {
        item["name"]: item.get("value")
        for item in props or []
        if "name" in item
    }


def to_decimal(value) -> Optional[Decimal]:
    """'2.32A' -> 2.32, '0.55kVA' -> 0.55, 'A' / '' / None -> None."""
    if value is None:
        return None

    match = _NUMBER_UNIT.match(str(value))
    if not match:
        return None

    try:
        return Decimal(match.group(1).replace(",", ""))
    except InvalidOperation:
        return None


def to_kva(value) -> Optional[Decimal]:
    """Apparent power always in kVA: '0.55kVA' -> 0.55, '550VA' -> 0.55."""
    number = to_decimal(value)
    if number is None:
        return None

    unit = _NUMBER_UNIT.match(str(value)).group(2).lower()
    if unit == "va":
        return number / 1000
    if unit == "mva":
        return number * 1000
    return number  # kVA (or no unit)


def to_dcim_models(
    results: Iterable[tuple[str, list[dict]]],
    model,
    usage_date: date,
) -> list:
    """Convert [(uuid, props), ...] into model instances for insert."""
    records = []

    for device_id, props in results:
        p = props_to_dict(props)

        records.append(
            model(
                device_id=p.get("Name") or device_id,
                site=p.get("Asset Tag") or DEFAULT_SITE,
                apparent_power=to_kva(p.get("Apparent Power Total")),
                input_current=to_decimal(p.get("Input Current")),
                usage_date=usage_date,
            )
        )

    return records


def chunked(seq: list, size: int) -> Iterator[list]:
    """Yield successive chunks of `size` from `seq`."""
    for i in range(0, len(seq), size):
        yield seq[i:i + size]


# =========================================================
# PROGRESS / TIMING
# =========================================================
def print_progress(index: int, total: int, start_time: float) -> None:
    """One-line progress with elapsed time and ETA."""
    elapsed = time.perf_counter() - start_time
    eta = (elapsed / index) * (total - index)

    print(
        f"\rCompleted {index}/{total} | "
        f"Elapsed: {elapsed:.2f}s | "
        f"ETA: {eta:.2f}s",
        end="",
    )


def print_summary(total: int, start_time: float) -> None:
    """Final timing summary."""
    total_time = time.perf_counter() - start_time

    print("\n")
    print("=" * 60)
    print(f"Finished retrieving {total} devices.")
    print(f"Total Time : {total_time:.2f} seconds")
    print(f"             {total_time / 60:.2f} minutes")
    print("=" * 60)
