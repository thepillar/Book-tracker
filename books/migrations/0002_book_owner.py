import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('books', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='book',
            name='owner',
            # A new required column needs a value for rows that already exist.
            # The table was emptied before this migration, so default=1 is only
            # used while adding the column and is not kept (preserve_default=False).
            field=models.ForeignKey(
                default=1,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='books',
                to=settings.AUTH_USER_MODEL,
            ),
            preserve_default=False,
        ),
    ]
