"""
Django management command to create test users for QRVerse.
Creates an admin, organizer, and participant user for testing.
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Create test users for QRVerse (admin, organizer, participant)'

    def handle(self, *args, **options):
        # Create Admin User
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@qrverse.com',
                'first_name': 'Admin',
                'last_name': 'User',
                'is_staff': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            admin_user.profile.role = 'admin'
            admin_user.profile.department = 'Administration'
            admin_user.profile.student_id = 'ADM001'
            admin_user.profile.save()
            self.stdout.write(self.style.SUCCESS(f'Created admin user: admin / admin123'))
        else:
            self.stdout.write(self.style.WARNING(f'Admin user already exists'))

        # Create Organizer User
        organizer_user, created = User.objects.get_or_create(
            username='organizer',
            defaults={
                'email': 'organizer@qrverse.com',
                'first_name': 'Event',
                'last_name': 'Organizer',
            }
        )
        if created:
            organizer_user.set_password('organizer123')
            organizer_user.save()
            organizer_user.profile.role = 'organizer'
            organizer_user.profile.department = 'Student Council'
            organizer_user.profile.student_id = 'ORG001'
            organizer_user.profile.save()
            self.stdout.write(self.style.SUCCESS(f'Created organizer user: organizer / organizer123'))
        else:
            self.stdout.write(self.style.WARNING(f'Organizer user already exists'))

        # Create Participant User
        participant_user, created = User.objects.get_or_create(
            username='participant',
            defaults={
                'email': 'participant@qrverse.com',
                'first_name': 'Test',
                'last_name': 'Participant',
            }
        )
        if created:
            participant_user.set_password('participant123')
            participant_user.save()
            participant_user.profile.role = 'participant'
            participant_user.profile.department = 'Computer Science'
            participant_user.profile.student_id = 'STU001'
            participant_user.profile.save()
            self.stdout.write(self.style.SUCCESS(f'Created participant user: participant / participant123'))
        else:
            self.stdout.write(self.style.WARNING(f'Participant user already exists'))

        self.stdout.write(self.style.SUCCESS('\nTest users created/updated successfully!'))
        self.stdout.write('\nTest Credentials:')
        self.stdout.write('  Admin:       admin / admin123')
        self.stdout.write('  Organizer:   organizer / organizer123')
        self.stdout.write('  Participant: participant / participant123')
