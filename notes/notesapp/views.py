from django.shortcuts import redirect, render
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from notesapp import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from .models import NotesModel
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login



# Create your views here.
@login_required
def index(request):
    if request.method == "POST":
        title = request.POST.get("title")
        note = request.POST.get("notes")

        if title and note:
            NotesModel.objects.create(
                user=request.user,
                title=title,
                notes=note,
            )
            return redirect("index")

    notes = NotesModel.objects.filter(user=request.user).order_by("-created_at")

    context = {
        "notes": notes,
    }

    return render(request, "notes/index.html", context)


@api_view(['POST'])
def register_api(request):
    serializer = serializers.UserRegisterSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.save() 
        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "message": "User created successfully",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "username": user.username
            },
            status=status.HTTP_201_CREATED
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




def login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            auth_login(request, user)
            return redirect("index")
        else:
            return render(request, "notes/login.html", {"error": "Invalid credentials"})

    return render(request, "notes/login.html")


def register(request):
    return render(request,"notes/register.html")


