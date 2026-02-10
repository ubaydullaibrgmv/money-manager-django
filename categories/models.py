from django.conf import settings
from django.db import models
from django.utils import translation

class Category(models.Model):
    CATEGORY_TYPE_CHOICES = (
        ("income", "Kirim (Income)"),
        ("expense", "Chiqim (Expense)"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="categories",
        help_text="Agar bo'sh bo'lsa, bu hamma uchun umumiy kategoriya hisoblanadi."
    )

    type = models.CharField(max_length=7, choices=CATEGORY_TYPE_CHOICES)

    name_en = models.CharField(max_length=50)
    name_uz = models.CharField(max_length=50)
    name_ru = models.CharField(max_length=50)

    icon = models.ImageField(upload_to='category_icons/', null=True, blank=True)
    color = models.CharField(max_length=7, default="#3498db", help_text="Hex formatda: #3498db")

    is_default = models.BooleanField(default=False, help_text="Tizim tomonidan berilgan standart kategoriya")
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def name(self):
        current_lang = translation.get_language() or 'en'
        return getattr(self, f'name_{current_lang}', self.name_en)

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"
        ordering = ['type', 'name_en']

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"