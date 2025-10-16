from django.urls import path
from .views import RegisterView, MyTokenObtainPairView, InternListView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', MyTokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path("interns/", InternListView.as_view(), name="intern-list"),


]
