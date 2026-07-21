import asyncio
import logging
import sys

# Configure stdout logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout
)

from app.core.notifications import NotificationService

async def main():
    print("Testing Brevo email delivery to: hemantpawade04@gmail.com")
    success = await NotificationService.send_email(
        to_email="hemantpawade04@gmail.com",
        subject="DineOS Live API Test",
        html_content="<h1>It works!</h1><p>This is a live test of the Brevo SMTP API from DineOS.</p>"
    )
    print("RESULT:", "SUCCESS" if success else "FAILED")

if __name__ == "__main__":
    asyncio.run(main())
