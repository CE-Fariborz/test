
from django.db import transaction
from rest_framework.exceptions import ValidationError

from .models import OfficeForm, FormHistory


WORKFLOW_TRANSITIONS = {
    'review': {
        'allowed': [OfficeForm.Status.RECEIVED],
        'new_status': OfficeForm.Status.REVIEWED,
        'description': 'فرم بازبینی شد.',
    },
    'inquiry': {
        'allowed': [OfficeForm.Status.REVIEWED],
        'new_status': OfficeForm.Status.INQUIRY,
        'description': 'فرم وارد مرحله استعلام شد.',
    },
    'approve': {
        'allowed': [
            OfficeForm.Status.REVIEWED,
            OfficeForm.Status.INQUIRY,
        ],
        'new_status': OfficeForm.Status.APPROVED,
        'description': 'فرم تأیید شد.',
    },
    'reject': {
        'allowed': [
            OfficeForm.Status.RECEIVED,
            OfficeForm.Status.REVIEWED,
            OfficeForm.Status.INQUIRY,
        ],
        'new_status': OfficeForm.Status.REJECTED,
        'description': 'فرم رد شد.',
    },
    'send': {
        'allowed': [OfficeForm.Status.APPROVED],
        'new_status': OfficeForm.Status.SENT,
        'description': 'فرم ارسال شد.',
    },
}


@transaction.atomic
def change_form_status(form_id, user, action, description=''):
    try:
        form = OfficeForm.objects.select_for_update().get(pk=form_id)
    except OfficeForm.DoesNotExist:
        raise ValidationError('فرم موردنظر پیدا نشد.')

    transition = WORKFLOW_TRANSITIONS.get(action)

    if not transition:
        raise ValidationError('عملیات موردنظر معتبر نیست.')

    if form.status not in transition['allowed']:
        raise ValidationError(
            f'این عملیات در وضعیت فعلی فرم امکان‌پذیر نیست.'
        )

    old_status = form.status
    new_status = transition['new_status']

    form.status = new_status
    form.updated_by = user
    form.save(update_fields=[
        'status',
        'updated_by',
        'updated_at',
    ])

    FormHistory.objects.create(
        form=form,
        actor=user,
        action=action,
        description=description or transition['description'],
        old_status=old_status,
        new_status=new_status,
    )

    return form
