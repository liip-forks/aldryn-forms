import json

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase, override_settings
from django.urls import reverse

from aldryn_forms.models import FormSubmission


class PrefixCodec:
    """Trivial reversible codec for tests."""

    @staticmethod
    def encode(value):
        return "encoded:" + value

    @staticmethod
    def decode(value):
        return value.removeprefix("encoded:")


def raw_data(submission):
    with connection.cursor() as cursor:
        cursor.execute(f"SELECT data FROM {FormSubmission._meta.db_table} WHERE id = %s", [submission.pk])
        return cursor.fetchone()[0]


class SubmissionDataFieldTest(TestCase):
    data = json.dumps([{"label": "Email", "name": "email", "value": "jane@example.com"}])

    def test_without_codec(self):
        submission = FormSubmission.objects.create(name="Test", data=self.data)
        self.assertEqual(raw_data(submission), self.data)
        self.assertEqual(FormSubmission.objects.get(pk=submission.pk).data, self.data)

    @override_settings(ALDRYN_FORMS_SUBMISSION_DATA_CODEC="tests.test_fields.PrefixCodec")
    def test_with_codec(self):
        submission = FormSubmission.objects.create(name="Test", data=self.data)
        self.assertEqual(raw_data(submission), "encoded:" + self.data)

        loaded = FormSubmission.objects.get(pk=submission.pk)
        self.assertEqual(loaded.data, self.data)
        self.assertEqual(loaded.get_form_data()[0].value, "jane@example.com")
        self.assertEqual(list(FormSubmission.objects.values_list("data", flat=True)), [self.data])

    @override_settings(ALDRYN_FORMS_SUBMISSION_DATA_CODEC="tests.test_fields.PrefixCodec")
    def test_admin_search_disabled_on_encoded_data(self):
        FormSubmission.objects.create(name="Test", data=self.data)
        user = get_user_model().objects.create(username="admin", is_active=True, is_staff=True, is_superuser=True)
        self.client.force_login(user)

        response = self.client.get(reverse("admin:aldryn_forms_formsubmission_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["cl"].search_fields, [])
        self.assertNotContains(response, 'id="searchbar"')
