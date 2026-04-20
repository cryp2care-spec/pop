from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('payouts', '0006_backfill_vault_ids'),
    ]

    operations = [
        migrations.AlterField(
            model_name='payoutapproval',
            name='status',
            field=models.CharField(
                choices=[
                    ('pending', 'Pending'),
                    ('approved', 'Approved'),
                    ('executed', 'Executed'),
                    ('expired', 'Expired'),
                    ('failed', 'Failed'),
                    ('missed', 'Missed'),
                ],
                db_index=True,
                default='pending',
                max_length=20,
            ),
        ),
    ]
