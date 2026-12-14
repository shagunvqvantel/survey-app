from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('surveys', '0002_question_max_options'),
    ]

    operations = [
        migrations.CreateModel(
            name='SurveySummary',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('text', models.TextField()),
                ('snapshot_hash', models.CharField(max_length=64)),
                ('completed_responses', models.PositiveIntegerField()),
                ('generated_at', models.DateTimeField(auto_now=True)),
                ('survey', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='summary', to='surveys.survey')),
            ],
        ),
    ]
