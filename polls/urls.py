from django.urls import path
from . import views

app_name = "polls"
urlpatterns = [
    path("", views.IndexView.as_view(), name="index"),
    path("<int:pk>/", views.DetailView.as_view(), name="detail"),
    path("<int:pk>/results/", views.ResultsView.as_view(), name="results"),
    path("<int:question_id>/vote/", views.vote, name="vote"),
    path("<int:question_id>/edit/", views.edit_question, name="edit_question"),
    path("<int:question_id>/check-code/", views.check_access_code, name="check_access_code"),
    path("<int:question_id>/set-code/", views.set_access_code, name="set_access_code"),
    path("search/", views.search_questions, name="search"),
]

