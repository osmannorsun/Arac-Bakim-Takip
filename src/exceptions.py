"""Uygulamaya özgü hata sınıfları (NFR-04: kullanıcıya anlaşılır uyarı)."""


class AppError(Exception):
    """Tüm uygulama hatalarının tabanı."""


class ValidationError(AppError):
    """Geçersiz kullanıcı girişi. `errors` alanı tüm hata mesajlarını tutar."""

    def __init__(self, errors):
        if isinstance(errors, str):
            errors = [errors]
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


class NotFoundError(AppError):
    """İstenen kayıt bulunamadı."""


class DuplicateError(AppError):
    """Aynı plakaya sahip kayıt zaten var."""
