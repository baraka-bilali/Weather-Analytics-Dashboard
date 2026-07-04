from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="City",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=255)),
                ("country", models.CharField(blank=True, max_length=100)),
                ("latitude", models.FloatField(blank=True, null=True)),
                ("longitude", models.FloatField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "verbose_name_plural": "Cities",
                "ordering": ["name"],
                "unique_together": {("name", "country")},
            },
        ),
        migrations.CreateModel(
            name="WeatherReport",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(
                    choices=[
                        ("pending", "En attente"),
                        ("processing", "En cours"),
                        ("completed", "Terminé"),
                        ("failed", "Échoué"),
                    ],
                    default="pending",
                    max_length=20,
                )),
                ("celery_group_id", models.CharField(blank=True, max_length=255)),
                ("temperature", models.FloatField(blank=True, null=True)),
                ("feels_like", models.FloatField(blank=True, null=True)),
                ("humidity", models.IntegerField(blank=True, null=True)),
                ("pressure", models.IntegerField(blank=True, null=True)),
                ("description", models.CharField(blank=True, max_length=255)),
                ("icon", models.CharField(blank=True, max_length=20)),
                ("wind_speed", models.FloatField(blank=True, null=True)),
                ("wind_direction", models.IntegerField(blank=True, null=True)),
                ("wind_gust", models.FloatField(blank=True, null=True)),
                ("uv_index", models.FloatField(blank=True, null=True)),
                ("comfort_index", models.FloatField(blank=True, null=True)),
                ("comfort_label", models.CharField(blank=True, max_length=100)),
                ("summary", models.TextField(blank=True)),
                ("raw_data", models.JSONField(blank=True, default=dict)),
                ("error_message", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("completed_at", models.DateTimeField(blank=True, null=True)),
                ("city", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="reports",
                    to="weather.city",
                )),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="SearchHistory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("city_name", models.CharField(max_length=255)),
                ("ip_address", models.GenericIPAddressField(blank=True, null=True)),
                ("user_agent", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("report", models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name="searches",
                    to="weather.weatherreport",
                )),
            ],
            options={
                "verbose_name_plural": "Search histories",
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="Forecast",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField()),
                ("temp_min", models.FloatField()),
                ("temp_max", models.FloatField()),
                ("humidity", models.IntegerField(blank=True, null=True)),
                ("description", models.CharField(blank=True, max_length=255)),
                ("icon", models.CharField(blank=True, max_length=20)),
                ("wind_speed", models.FloatField(blank=True, null=True)),
                ("report", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="forecasts",
                    to="weather.weatherreport",
                )),
            ],
            options={
                "ordering": ["date"],
                "unique_together": {("report", "date")},
            },
        ),
        migrations.CreateModel(
            name="AirQuality",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("aqi", models.IntegerField()),
                ("aqi_level", models.CharField(
                    choices=[
                        ("good", "Bon"),
                        ("fair", "Correct"),
                        ("moderate", "Modéré"),
                        ("poor", "Mauvais"),
                        ("very_poor", "Très mauvais"),
                    ],
                    max_length=20,
                )),
                ("pm2_5", models.FloatField(blank=True, null=True)),
                ("pm10", models.FloatField(blank=True, null=True)),
                ("co", models.FloatField(blank=True, null=True)),
                ("no2", models.FloatField(blank=True, null=True)),
                ("o3", models.FloatField(blank=True, null=True)),
                ("so2", models.FloatField(blank=True, null=True)),
                ("report", models.OneToOneField(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="air_quality",
                    to="weather.weatherreport",
                )),
            ],
        ),
        migrations.CreateModel(
            name="TaskExecution",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("task_type", models.CharField(
                    choices=[
                        ("current_weather", "Météo actuelle"),
                        ("forecast", "Prévisions 5 jours"),
                        ("air_quality", "Qualité de l'air"),
                        ("wind", "Informations vent"),
                        ("uv_index", "Indice UV"),
                        ("comfort_index", "Indice de confort"),
                        ("summary", "Résumé naturel"),
                    ],
                    max_length=30,
                )),
                ("celery_task_id", models.CharField(max_length=255, unique=True)),
                ("status", models.CharField(
                    choices=[
                        ("pending", "En attente"),
                        ("running", "En cours"),
                        ("completed", "Terminée"),
                        ("failed", "Échouée"),
                        ("retry", "Nouvelle tentative"),
                    ],
                    default="pending",
                    max_length=20,
                )),
                ("worker_name", models.CharField(blank=True, max_length=255)),
                ("result", models.JSONField(blank=True, default=dict)),
                ("error_message", models.TextField(blank=True)),
                ("retry_count", models.IntegerField(default=0)),
                ("started_at", models.DateTimeField(blank=True, null=True)),
                ("completed_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("report", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="task_executions",
                    to="weather.weatherreport",
                )),
            ],
            options={"ordering": ["task_type"]},
        ),
    ]
