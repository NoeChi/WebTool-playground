"""月度點擊重置排程器"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

from src.core.config import settings
from src.core.database import get_sync_db
from src.services.click_service import ClickService


def reset_monthly_clicks() -> None:
    """重置所有工具的月點擊數"""
    db = get_sync_db()
    try:
        click_service = ClickService(db)
        count = click_service.reset_monthly_clicks()
        print(f"✅ 月度點擊數重置完成，共重置 {count} 個工具")
    finally:
        db.close()


def create_scheduler() -> BackgroundScheduler:
    """建立排程器"""
    scheduler = BackgroundScheduler()

    # 取得時區
    timezone = pytz.timezone(settings.TIMEZONE)

    # 每月第一天午夜（台北時間）重置月點擊數
    scheduler.add_job(
        reset_monthly_clicks,
        trigger=CronTrigger(
            day=1,
            hour=0,
            minute=0,
            timezone=timezone,
        ),
        id="reset_monthly_clicks",
        name="重置月度點擊數",
        replace_existing=True,
    )

    return scheduler


# 全域排程器實例
scheduler: BackgroundScheduler | None = None


def start_scheduler() -> None:
    """啟動排程器"""
    global scheduler
    if scheduler is None:
        scheduler = create_scheduler()
        scheduler.start()
        print("📅 排程器已啟動")


def stop_scheduler() -> None:
    """停止排程器"""
    global scheduler
    if scheduler is not None:
        scheduler.shutdown()
        scheduler = None
        print("📅 排程器已停止")
