from django.core.management.base import BaseCommand

from apps.weather.models import City


class Command(BaseCommand):
    help = "Seed sample cities for demonstration"

    def handle(self, *args, **options):
        cities = [
            ("Kinshasa", "CD", -4.4419, 15.2663),
            ("Paris", "FR", 48.8566, 2.3522),
            ("London", "GB", 51.5074, -0.1278),
            ("New York", "US", 40.7128, -74.0060),
            ("Tokyo", "JP", 35.6762, 139.6503),
        ]
        for name, country, lat, lon in cities:
            City.objects.get_or_create(
                name=name, country=country,
                defaults={"latitude": lat, "longitude": lon},
            )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(cities)} cities"))
