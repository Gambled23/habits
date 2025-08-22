from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django.utils import timezone
from main.models import Habit, Completions
from dateutil.relativedelta import relativedelta
from faker import Faker
import random

class Command(BaseCommand):
    help = "Creates some habits and completions for display porposooss"

    def handle(self, *args, **options):
        fake = Faker()
        goal_type_list = ['DA', 'DA', 'DA', 'DA', 'WK', 'WK', 'MN']
        user = User.objects.get(username='juan')
        if not user:
            user = User.objects.create_user('juan', 'juan@gmail.com', 'juan')

        habits = Habit.objects.filter(user=user)
        habits.delete()
        
        # Create habits
        for i in range(random.randint(1,15)):
            Habit(
                user = user,
                name = fake.sentence(),
                color = "#%06x" % random.randint(0, 0xFFFFFF),
                description = fake.sentence() if bool(random.getrandbits(1)) else '',
                goal_times = random.randint(0,4),
                goal_frequency = random.randint(1,20),
                goal_type = random.choice(goal_type_list),
            ).save()
        
        # Create completions
        for i in range(random.randint(1,2000)):
            Completions(
                user = user,
                habit = Habit.objects.filter(user=user).order_by('?').first(),
                day = timezone.now() - relativedelta(days=random.randint(1,250)),
            ).save()


        self.stdout.write(
            self.style.SUCCESS('Database seeded')
        )