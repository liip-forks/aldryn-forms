from django.db import migrations

import aldryn_forms.fields


class Migration(migrations.Migration):

    dependencies = [
        ("aldryn_forms", "0024_alter_formplugin_action_backend_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="formsubmission",
            name="data",
            field=aldryn_forms.fields.SubmissionDataField(blank=True, editable=False),
        ),
        migrations.AlterField(
            model_name="submittedtobesent",
            name="data",
            field=aldryn_forms.fields.SubmissionDataField(blank=True, editable=False),
        ),
    ]
