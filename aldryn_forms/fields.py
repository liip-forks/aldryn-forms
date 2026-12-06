"""
The AldrynFormsPageField class, unlike the PageField class, also displays unpublished pages.
"""
from django.conf import settings
from django.db import models
from django.utils.module_loading import import_string

from djangocms_link.fields import LinkField, LinkFormField

from .widgets import LinkWidget


class AldrynLinkFormField(LinkFormField):

    widget = LinkWidget


class AldrynFormsLinkField(LinkField):

    def formfield(self, **kwargs):
        kwargs.setdefault("form_class", AldrynLinkFormField)
        return super().formfield(**kwargs)


def get_submission_data_codec():
    """
    Return the object configured in settings.ALDRYN_FORMS_SUBMISSION_DATA_CODEC, or None.

    The codec must provide ``encode(value: str) -> str`` and ``decode(value: str) -> str``.
    """
    codec_path = getattr(settings, "ALDRYN_FORMS_SUBMISSION_DATA_CODEC", None)
    return import_string(codec_path) if codec_path else None


class SubmissionDataField(models.TextField):
    """
    TextField holding the submitted form data.

    When settings.ALDRYN_FORMS_SUBMISSION_DATA_CODEC is set (e.g. to encrypt the data at rest),
    values are encoded before being written to the database and decoded when loaded from it.
    Database lookups on the encoded value (e.g. `data__icontains`) are then meaningless.
    """

    def from_db_value(self, value, expression, connection):
        codec = get_submission_data_codec()
        if value is None or codec is None:
            return value
        return codec.decode(value)

    def get_prep_value(self, value):
        value = super().get_prep_value(value)
        codec = get_submission_data_codec()
        if value is None or codec is None:
            return value
        return codec.encode(value)
