from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.utils import timezone
from .models import Habit, Completions
from django.contrib.auth.decorators import login_required
import calendar
from datetime import date, timedelta, datetime
from dateutil.relativedelta import relativedelta
import random



@login_required
def index(request):
    user = request.user
    random_color = "%06x" % random.randint(0, 0xFFFFFF)
    habits = Habit.objects.filter(user=user)

    #Get last 7 days name and number
    today = date.today()
    date_dict = {}

    for i in range(7):
        current_date = today - timedelta(days=i)
        day_name = calendar.day_abbr[current_date.weekday()]
        date_dict[current_date.strftime("%#d")] = day_name

    date_dict = dict(reversed(date_dict.items())) #revert

    # Get completions from last 7 days
    seven_days_ago = timezone.now() - timedelta(days=7)
    completions = Completions.objects.filter(user = user, day__gte=seven_days_ago)
    habit_goals = {}
    for habit in habits:
        goal_times = habit.goal_times
        goal_frequency = habit.goal_frequency
        goal_type = habit.goal_type
        aux_habit = Habit.objects.get(id = habit.id)
        
        if goal_times == 0: # if no goal set
            habit_goals[habit.id] = -1
        else:
            match goal_type:
                case 'DA':
                    time_frame = timezone.now() - relativedelta(days=goal_frequency)
                case 'WK':
                    time_frame = timezone.now() - relativedelta(weeks=goal_frequency)
                case 'MN':
                    time_frame = timezone.now() - relativedelta(months=goal_frequency)
            aux_completions = Completions.objects.filter(user = user, habit=aux_habit, day__gte=time_frame)
            goal_completed = (((aux_completions.count() * 100) / goal_times)/100)

            habit_goals[habit.id] = goal_completed
    
    #Get monthly completions for line chart
    monthly_completions = {}
    for habit in habits:
        aux_habit = Habit.objects.get(id = habit.id)
        aux_list = []
        for i in range(0,6,1):
            now =  timezone.now() - relativedelta(months=i)
            time_frame_1 = datetime(now.year, now.month, 1, 0, 0, 0)
            time_frame_2 = datetime(now.year, now.month, calendar.monthrange(now.year, now.month)[1], 23, 59, 59)
            times_month = Completions.objects.filter(user = user, habit=aux_habit, day__gte=time_frame_1, day__lte=time_frame_2)
            aux_list.append(times_month.count())
        monthly_completions[habit.id] = aux_list[::-1]
    
    # get percentage goals meet
    total_goals_met = 0
    total_empty_goals = 0
    total_habits = len(habit_goals)
    for x in habit_goals.values():
        if x >= 1:
            total_goals_met += 1
        if x == -1:
            total_empty_goals += 1
    total_habits -= total_empty_goals
    try:
        total_goals_met /= total_habits
    except:
        total_goals_met = 0 
    

    context = {
        'random_color': random_color,
        'habits': habits,
        'date_dict': date_dict,
        'completions': completions,
        'habit_goals': habit_goals,
        'monthly_completions': monthly_completions,
        'total_goals_met': total_goals_met,
    }
    return render(request, 'index.html', context)

@login_required
def create_habit(request):
    name = request.POST.get('name')
    color = request.POST.get('color')
    description = request.POST.get('description')
    goal_times = request.POST.get('goal_times')
    goal_frequency = request.POST.get('goal_frequency')
    goal_type = request.POST.get('goal_type')
    user = request.user

    habit = Habit(
        name = name,
        color = color,
        description = description,
        goal_times = goal_times,
        goal_frequency = goal_frequency,
        goal_type = goal_type,
        user = user
    )
    habit.save()
    
    return redirect("/")

@login_required
def delete_habit(request):
    habit_id = request.POST.get('delete_habit_id')
    Habit.objects.get(id = habit_id).delete()
    return redirect("/")

@login_required
def edit_habit(request):
    habit_id = request.POST.get('edit_habit_id')
    habit = Habit.objects.get(id=habit_id)
    habit.name = request.POST.get('name')
    habit.color = request.POST.get('color')
    habit.description = request.POST.get('description')
    habit.goal_times = request.POST.get('goal_times')
    habit.goal_frequency = request.POST.get('goal_frequency')
    habit.goal_type = request.POST.get('goal_type')
    habit.save()

    return redirect("/")

@login_required
def update_completion(request):
    user = request.user
    habit_id = request.POST.get('habit_id')
    habit = Habit.objects.get(id=habit_id)
    day = int(request.POST.get('day'))
    done = request.POST.get('done')

    # format date
    today = date.today()
    month = int(today.strftime("%m"))
    year = int(today.strftime("%Y"))

    if day > int(today.strftime("%d")): # If the day is from last month
        if month == 1: # If today is january first
            month = 12
            year -= 1
        else:
            month -= 1
    
    completion_date = datetime(year, month, day, 12,0,0)

    if done == 'true':
        completion = Completions(
            user = user,
            habit = habit,
            day = completion_date,
        )
        completion.save()
    else:
        completion = Completions.objects.filter(day=completion_date, habit = habit, user=user) #filter instead of get in case there are multiple entries of the same day (shouldnt happen)
        completion.delete()

    return HttpResponse('good')

@login_required
def get_habit_graphs(request, habit_id):
    user = request.user
    habit = Habit.objects.get(id=habit_id)
    total_completions = Completions.objects.filter(user=user, habit=habit).count()

    this_week = Completions.objects.filter(
        user=user, habit=habit, 
        day__gte=timezone.now() - relativedelta(days=datetime.now().isoweekday() + 1),
        day__lte=timezone.now()).count()
    last_week = Completions.objects.filter(
        user=user, habit=habit, 
        day__gte=timezone.now() - relativedelta(weeks=datetime.now().isoweekday() + 7 ),
        day__lte=timezone.now() - relativedelta(days=datetime.now().isoweekday() + 1)).count()
    try:
        weekly_comparision_percentage = int((100 - ((this_week * 100) / last_week)) * -1)
    except:
        weekly_comparision_percentage = 0

    now =  timezone.now()
    this_month = Completions.objects.filter(
        user=user, habit=habit, 
        day__gte = datetime(now.year, now.month, 1, 0, 0, 0),
        day__lte = datetime(now.year, now.month, calendar.monthrange(now.year, now.month)[1], 23, 59, 59))
    last_month = Completions.objects.filter(
        user=user, habit=habit, 
        day__gte = datetime(now.year, now.month-1, 1, 0, 0, 0),
        day__lte = datetime(now.year, now.month-1, calendar.monthrange(now.year, now.month-1)[1], 23, 59, 59))
    try:
        monthly_comparision_percentage = int((100 - ((this_month.count() * 100) / last_month.count())) * -1)
    except:
        monthly_comparision_percentage = 0

    this_year = Completions.objects.filter(
        user=user, habit=habit, 
        day__gte=timezone.now() - relativedelta(years=1),
        day__lte=timezone.now()).count()
    last_year = Completions.objects.filter(
        user=user, habit=habit, 
        day__gte=timezone.now() - relativedelta(years=2),
        day__lte=timezone.now() - relativedelta(years=1)).count()
    try:
        yearly_comparision_percentage = int((100 - ((this_year * 100) / last_year)) * -1)
    except:
        yearly_comparision_percentage = 0
    
    # Frequencies
    monthly_frequency = {}
    for x in range(12):
        weekly_frequency = {'Sun':None, 'Mon':None, 'Tue':None, 'Wed':None, 'Thu':None, 'Fri':None, 'Sat':None}
        frequencies_list = []
        now = timezone.now() - relativedelta(months=x)
        for i in range(1,8):
            frequencies_list.append(Completions.objects.filter(habit=habit, 
                                                                user=user, 
                                                                day__week_day = i, 
                                                                day__month = now.month).count())
        max_val = max(frequencies_list)
        min_val = min(frequencies_list)
        for idx, i in enumerate(frequencies_list):
            total_range = max_val - min_val
            try: 
                percentage = i / total_range
            except:
                percentage = 0
            frequencies_list[idx] = 20 * percentage
        for idx, key in enumerate(weekly_frequency):
            weekly_frequency[key] = frequencies_list[idx]
        monthly_frequency[now.month] = weekly_frequency
    monthly_frequency = dict(reversed(monthly_frequency.items())) #revert
    month_dict = {}
    for key, value in monthly_frequency.items():
        month = date(1900, key, 1).strftime('%b')
        month_dict[month] = value
    monthly_frequency = month_dict

    #Calendar
    total_days_month = calendar.monthrange(datetime.now().year, datetime.now().month)[1]
    days_in_month = []
    now = datetime.now()
    start_day = datetime(now.year, now.month, 1).weekday()
    for i in range(start_day + 1):
        days_in_month.append(0)
    for i in range(1,total_days_month + 1):
        days_in_month.append(i)
    this_month = Completions.objects.filter(
        user=user, habit=habit, 
        day__gte=timezone.now() - relativedelta(days=datetime.now().day),
        day__lte=timezone.now())
    monthly_completions = []
    for i in this_month:
        monthly_completions.append(i.day.day)
    month_name = datetime.now().strftime("%B")
    
    context = {
        'habit': habit,
        'total_completions': total_completions,
        'weekly_comparision_percentage': weekly_comparision_percentage,
        'monthly_comparision_percentage': monthly_comparision_percentage,
        'yearly_comparision_percentage': yearly_comparision_percentage,
        'monthly_frequency': monthly_frequency,
        'max_val': max_val,
        'days_in_month': days_in_month,
        'monthly_completions': monthly_completions,
        'month_name': month_name,
    }
    return render(request, 'habit_graphs.html', context)

@login_required
def get_close_graphs_button(request, habit_id):
    habit = Habit.objects.get(id=habit_id)
    context = {
        'habit': habit,
    }

    return render(request, 'get_close_graphs_button.html', context   )

@login_required
def get_open_graphs_button(request, habit_id):
    habit = Habit.objects.get(id=habit_id)
    context = {
        'habit': habit,
    }
    return render(request, 'get_open_graphs_button.html', context   )

@login_required 
def get_goal_percentage(request, habit_id):
    user = request.user
    habit = Habit.objects.get(id=habit_id)
    habit_goals = {}
    goal_times = habit.goal_times
    goal_frequency = habit.goal_frequency
    goal_type = habit.goal_type
    aux_habit = Habit.objects.get(id = habit.id)
    
    if goal_times == 0: # if no goal set
        habit_goals[habit.id] = -1
    else:
        match goal_type:
            case 'DA':
                time_frame = timezone.now() - relativedelta(days=goal_frequency)
            case 'WK':
                time_frame = timezone.now() - relativedelta(weeks=goal_frequency)
            case 'MN':
                time_frame = timezone.now() - relativedelta(months=goal_frequency)
        aux_completions = Completions.objects.filter(user = user, habit=aux_habit, day__gte=time_frame)
        goal_completed = (((aux_completions.count() * 100) / goal_times)/100)

        habit_goals[habit.id] = goal_completed

    context = {
        'habit': habit,
        'habit_goals': habit_goals
    }
    return render(request, 'goal_percentage.html', context)