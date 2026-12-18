
from django.conf import settings
from django.db import models


class OfficeForm(models.Model):

    class Status(models.TextChoices):
        RECEIVED = 'received', 'دریافت‌شده'
        REVIEWED = 'reviewed', 'بازبینی‌شده'
        INQUIRY = 'inquiry', 'در حال استعلام'
        APPROVED = 'approved', 'تأییدشده'
        SENT = 'sent', 'ارسال‌شده'
        REJECTED = 'rejected', 'ردشده'

    class SourceType(models.TextChoices):
        WORD = 'word', 'Word'
        JSON = 'json', 'JSON'
        MANUAL = 'manual', 'دستی'

    title = models.CharField(max_length=255)

    # Extracted text from Word or editable form content
    content = models.TextField(blank=True)

    # Structured form data
    data = models.JSONField(default=dict, blank=True)

    # Original uploaded file
    source_file = models.FileField(
        upload_to='forms/%Y/%m/',
        blank=True,
        null=True
    )

    source_type = models.CharField(
        max_length=10,
        choices=SourceType.choices,
        default=SourceType.MANUAL
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.RECEIVED
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='created_forms'
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='updated_forms'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class FormHistory(models.Model):

    form = models.ForeignKey(
        OfficeForm,
        on_delete=models.CASCADE,
        related_name='history'
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='form_actions'
    )

    action = models.CharField(max_length=30)

    description = models.TextField(blank=True)

    old_status = models.CharField(
        max_length=20,
        choices=OfficeForm.Status.choices,
        blank=True
    )

    new_status = models.CharField(
        max_length=20,
        choices=OfficeForm.Status.choices,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.form.title} - {self.action}'
