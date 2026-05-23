import ssl
from django.core.mail.backends.smtp import EmailBackend


class UnverifiedSSLEmailBackend(EmailBackend):
    """SMTP backend that skips SSL certificate verification."""

    @property
    def ssl_context(self):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        if self.ssl_certfile or self.ssl_keyfile:
            ctx.load_cert_chain(self.ssl_certfile, self.ssl_keyfile)
        return ctx
