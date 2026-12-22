
from PySide6.QtWebEngineCore import QWebEngineUrlRequestInterceptor


class AdBlocker(QWebEngineUrlRequestInterceptor):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.enabled = True

        # Basic advertising and tracking domains
        self.blocked_domains = {
            "doubleclick.net",
            "googlesyndication.com",
            "googleadservices.com",
            "adservice.google.com",
            "adnxs.com",
            "taboola.com",
            "outbrain.com",
            "popads.net",
            "popcash.net",
            "adsterra.com"
        }

    def interceptRequest(self, info):

        if not self.enabled:
            return

        url = info.requestUrl()
        host = url.host().lower()

        for domain in self.blocked_domains:

            if host == domain or host.endswith("." + domain):
                info.block(True)
                return

    def toggle(self, enabled):

        self.enabled = enabled
