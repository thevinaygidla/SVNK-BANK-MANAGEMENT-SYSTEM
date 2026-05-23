import secrets
import string
import csv
import logging
from datetime import date
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F
from django.http import HttpResponse
from django.conf import settings
from django.core.paginator import Paginator
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
from django.utils import timezone

from .models import Contact, UserProfile, Transaction
from .forms import DepositForm, WithdrawForm, StatementFilterForm


def _generate_12_digit_account_number():
    digits = string.digits
    for _ in range(100):
        acct = ''.join(secrets.choice(digits) for _ in range(12))
        if not UserProfile.objects.filter(account_number=acct).exists():
            return acct
    return None


# ---- CONTACT ----
def contactus(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        message = request.POST.get('message', '').strip()

        errors = []
        if not name:
            errors.append('Name is required.')
        if not email:
            errors.append('Email is required.')
        if not message:
            errors.append('Message is required.')

        if errors:
            for err in errors:
                messages.error(request, err)
            return render(request, 'contactus.html', {
                'name': name, 'email': email, 'phone': phone, 'message': message
            })

        Contact.objects.create(name=name, email=email, phone=phone, message=message)
        return redirect('success')

    name = request.GET.get('name', '')
    email = request.GET.get('email', '')
    phone = request.GET.get('phone', '')
    message = request.GET.get('message', '')
    return render(request, 'contactus.html', {
        'name': name, 'email': email, 'phone': phone, 'message': message
    })


def success(request):
    return render(request, 'success.html')


# ---- REGISTER ----
def register(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        account_type = request.POST.get('account_type', '')
        gender = request.POST.get('gender', '')
        dob = request.POST.get('dob', '')
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        postal_code = request.POST.get('postal_code', '').strip()
        phone = request.POST.get('phone', '').strip()

        ctx = {
            'first_name': first_name, 'last_name': last_name, 'email': email,
            'account_type': account_type, 'gender': gender, 'dob': dob,
            'address': address, 'city': city, 'postal_code': postal_code, 'phone': phone,
        }

        if password != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'register.html', ctx)

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'register.html', ctx)

        try:
            validate_password(password)
        except ValidationError as e:
            for err in e.messages:
                messages.error(request, err)
            return render(request, 'register.html', ctx)

        if dob:
            from datetime import datetime as dt
            try:
                dob_date = dt.strptime(dob, '%Y-%m-%d').date()
                if dob_date >= timezone.now().date():
                    messages.error(request, 'Date of birth must be in the past.')
                    return render(request, 'register.html', ctx)
            except ValueError:
                messages.error(request, 'Invalid date format.')
                return render(request, 'register.html', ctx)

        user = User.objects.create_user(
            username=email, email=email, password=password,
            first_name=first_name, last_name=last_name
        )

        account_number = _generate_12_digit_account_number()

        UserProfile.objects.create(
            user=user, phone=phone, gender=gender, dob=dob,
            address=address, account_number=account_number,
            account_type=account_type, city=city, postal_code=postal_code,
        )

        subject = f"Congrats {first_name} {last_name} — Your account is ready"
        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', settings.EMAIL_HOST_USER)

        login_url = f"{request.scheme}://{request.get_host()}/Mylogin/"
        context = {
            'first_name': first_name, 'last_name': last_name,
            'email': email, 'account_number': account_number,
            'login_url': login_url,
        }
        text_content = render_to_string('email/welcome_email.txt', context)
        html_content = render_to_string('email/welcome_email.html', context)

        try:
            msg = EmailMultiAlternatives(subject, text_content, from_email, [email])
            msg.attach_alternative(html_content, 'text/html')
            msg.send()
            messages.success(request, 'Account created! A confirmation email has been sent.')
        except Exception as e:
            logger = logging.getLogger(__name__)
            logger.exception('Failed to send welcome email')
            messages.warning(request, 'Account created, but confirmation email could not be sent.')

        return redirect('login')

    return render(request, 'register.html')


# ---- LOGIN / LOGOUT ----
def Mylogin(request):
    if request.method == 'POST':
        username = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        if not username or not password:
            messages.error(request, 'Please enter both email and password.')
            return render(request, 'login.html', {'email': username})

        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('welcome')
        else:
            messages.error(request, 'Invalid email or password.')
            return render(request, 'login.html', {'email': username})

    return render(request, 'login.html')


def Mylogout(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('home')
    return redirect('home')


# ---- DASHBOARD ----
@login_required
def welcome(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    balance = profile.balance if profile else 0
    return render(request, 'welcome.html', {'balance': balance, 'profile': profile})


# ---- DEPOSIT ----
@login_required
def deposit(request):
    profile = get_object_or_404(UserProfile, user=request.user)
    if request.method == 'POST':
        form = DepositForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            description = form.cleaned_data.get('description', '')
            with transaction.atomic():
                UserProfile.objects.filter(pk=profile.pk).update(balance=F('balance') + amount)
                profile.refresh_from_db()
                Transaction.objects.create(
                    profile=profile, tx_type='deposit', amount=amount,
                    description=description, balance_after=profile.balance,
                )
            messages.success(request, f"Deposit successful. New balance: ₹{profile.balance:.2f}")
            return redirect('deposit')
    else:
        form = DepositForm()
    return render(request, 'deposit.html', {'form': form, 'balance': profile.balance})


# ---- WITHDRAW ----
@login_required
def withdraw(request):
    profile = get_object_or_404(UserProfile, user=request.user)
    if request.method == 'POST':
        form = WithdrawForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            description = form.cleaned_data.get('description', '')
            with transaction.atomic():
                profile_locked = UserProfile.objects.select_for_update().get(pk=profile.pk)
                if profile_locked.balance < amount:
                    messages.error(request, 'Insufficient balance.')
                    return render(request, 'withdraw.html', {'form': form, 'balance': profile_locked.balance})
                UserProfile.objects.filter(pk=profile.pk).update(balance=F('balance') - amount)
                profile_locked.refresh_from_db()
                Transaction.objects.create(
                    profile=profile_locked, tx_type='withdraw', amount=amount,
                    description=description, balance_after=profile_locked.balance,
                )
            messages.success(request, f"Withdrawal successful. New balance: ₹{profile_locked.balance:.2f}")
            return redirect('withdraw')
    else:
        form = WithdrawForm()
    return render(request, 'withdraw.html', {'form': form, 'balance': profile.balance})


# ---- STATEMENT ----
@login_required
def statement(request):
    profile = get_object_or_404(UserProfile, user=request.user)
    form = StatementFilterForm(request.GET or None)
    txs = Transaction.objects.filter(profile=profile)

    if not request.GET:
        since = timezone.now() - timezone.timedelta(days=30)
        txs = txs.filter(created_at__gte=since)

    if form.is_valid():
        choice = form.cleaned_data.get('choice')
        month = form.cleaned_data.get('month')
        year = form.cleaned_data.get('year')
        date_from = form.cleaned_data.get('date_from')
        date_to = form.cleaned_data.get('date_to')

        if choice == 'month' and month and year:
            start = date(year, month, 1)
            end = date(year + 1 if month == 12 else year, 1 if month == 12 else month + 1, 1)
            txs = txs.filter(created_at__gte=start, created_at__lt=end)
        elif choice == 'year' and year:
            start, end = date(year, 1, 1), date(year + 1, 1, 1)
            txs = txs.filter(created_at__gte=start, created_at__lt=end)
        elif choice == 'range' and date_from:
            if date_to:
                txs = txs.filter(created_at__date__gte=date_from, created_at__date__lte=date_to)
            else:
                txs = txs.filter(created_at__date__gte=date_from)
    else:
        if request.GET:
            messages.warning(request, 'Invalid filter values. Showing default results.')

    txs = txs.order_by('-created_at')

    if 'download' in request.GET:
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename=statement_{request.user.username}.csv'
        response.write('\ufeff')
        writer = csv.writer(response)
        writer.writerow(['Date', 'Type', 'Amount', 'Balance After', 'Description'])
        for tx in txs:
            writer.writerow([
                tx.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                tx.get_tx_type_display(),
                f"₹{tx.amount}",
                f"₹{tx.balance_after}",
                tx.description or '',
            ])
        return response

    paginator = Paginator(txs, 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'statement.html', {
        'form': form,
        'transactions': page_obj,
        'balance': profile.balance,
    })
