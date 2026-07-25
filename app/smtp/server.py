from aiosmtpd.controller import Controller
from app.smtp.handlers import MessageHandler
from app.config import settings


async def start_smtp_server() -> None:
    handler = MessageHandler()
    controller = Controller(handler, hostname=settings.smtp_host, port=settings.smtp_port)
    controller.start()
    return controller


async def stop_smtp_server(controller) -> None:
    controller.stop()