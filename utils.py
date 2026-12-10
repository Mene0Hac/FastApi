from datetime import date, datetime
from typing import Optional
from zoneinfo import ZoneInfo

BUSINESS_TIMEZONE = ZoneInfo("Europe/Moscow")

def business_today() -> date:
    return datetime.now(BUSINESS_TIMEZONE).date()


def calculate_days_until_deadline(
    deadline_at: Optional[date], today: Optional[date] = None
) -> Optional[int]:
    if deadline_at is None:
        return None
    return (deadline_at - (today or business_today())).days


def calculate_urgency(deadline_at: Optional[date], today: Optional[date] = None) -> bool:
    days = calculate_days_until_deadline(deadline_at, today=today)
    return False if days is None else days <= 3


def determine_quadrant(is_important: bool, is_urgent: bool) -> str:
    if is_important and is_urgent:
        return "Q1"
    if is_important and not is_urgent:
        return "Q2"
    if not is_important and is_urgent:
        return "Q3"
    return "Q4"


def calculate_status_message(deadline_at: Optional[date], today: Optional[date] = None) -> str:
    days = calculate_days_until_deadline(deadline_at, today=today)
    if days is None:
        return "Дедлайн не указан"
    if days < 0:
        return "Задача просрочена"
    if days == 0:
        return "Дедлайн сегодня"
    return "Все идет по плану!"
