from django.shortcuts import render, redirect
def home(request):
    if request.user.is_authenticated:
        return redirect('welcome')
    return render(request,'base.html')