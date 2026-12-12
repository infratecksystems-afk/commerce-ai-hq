import pytest


@pytest.fixture(autouse=True)
def _no_live_credentials(monkeypatch):
    """Tests never reach a real store or bot, even when the session has real credentials in its environment."""
    for k in ("SHOPIFY_SHOP", "SHOPIFY_CLIENT_ID", "SHOPIFY_CLIENT_SECRET", "TELEGRAM_BOT_TOKEN", "TELEGRAM_OWNER_CHAT_ID",
              "ANTHROPIC_API_KEY"):
        monkeypatch.delenv(k, raising=False)
