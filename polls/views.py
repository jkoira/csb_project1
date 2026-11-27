import hashlib
from django.db.models import F
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views import generic
from django.contrib.auth.decorators import login_required
from .models import Choice, Question
#FIX for flaw 2: import Django's password hashers.
#from django.contrib.auth.hashers import make_password, check_password
import logging

logger = logging.getLogger(__name__)

class IndexView(generic.ListView):
    template_name = "polls/index.html"
    context_object_name = "latest_question_list"

    def get_queryset(self):
        """Return the last five published questions."""
        return Question.objects.order_by("-pub_date")[:5]


class DetailView(generic.DetailView):
    model = Question
    template_name = "polls/detail.html"


class ResultsView(generic.DetailView):
    model = Question
    template_name = "polls/results.html"


def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST["choice"])
    except (KeyError, Choice.DoesNotExist):
        # Redisplay the question voting form.
        return render(
            request,
            "polls/detail.html",
            {
                "question": question,
                "error_message": "You didn't select a choice.",
            },
        )
    else:
        selected_choice.votes = F("votes") + 1
        selected_choice.save()
        # Always return an HttpResponseRedirect after successfully dealing
        # with POST data. This prevents data from being posted twice if a
        # user hits the Back button.
        return HttpResponseRedirect(reverse("polls:results", args=(question.id,)))

@login_required
def edit_question(request, question_id):
    # FLAW 1: Broken Access Control (A01:2021)
    # VULNERABLE: Does not check whether the user owns the question.
    question = get_object_or_404(Question, pk=question_id)

    # FIX for flaw 1: Restrict editing to the question's owner.
    #question = get_object_or_404(Question, pk=question_id, owner=request.user)

    if request.method == "POST":
        question.question_text = request.POST.get("question_text", "")
        question.save()
        #FIX FOR FLAW 5: Log succesfull question edits.
        #logger.warning(
            #"Question edited: user=%s, question_id=%s",
            #request.user.username,
            #question.id,
        #)
        return HttpResponseRedirect(
            reverse("polls:detail", args=(question.id,))
        )

    return render(
        request,
        "polls/edit_question.html",
        {"question": question}
    )

# FLAW 2: Cryptographic Failures (A02:2021)
# Vulnerable: access codes are verified using unsalted SHA-256.

def check_access_code(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    if request.method == "POST":
        entered_code = request.POST.get("access_code", "")

        entered_hash = hashlib.sha256(
            entered_code.encode()
        ).hexdigest()

        if entered_hash == question.access_code_hash:
        # FIX for FLAW 2:
        # Store access codes using make_password() instead of hashlib.sha256().
        # When checking an access code, replace the SHA-256 comparison with:
        #if check_password(entered_code, question.access_code_hash):
            message = "Correct access code!"
        else:
            message = "Incorrect access code!"

        return render(
            request,
            "polls/check_access_code.html",
            {"question": question, "message": message}
        )

    return render(
        request,
        "polls/check_access_code.html",
        {"question": question}
    )

# FLAW 2: Cryptographic Failures (A02:2021)
# Vulnerable: access codes are stored using unsalted SHA-256.

@login_required
def set_access_code(request, question_id):
    question = get_object_or_404(
        Question,
        pk=question_id,
        owner=request.user
    )

    if request.method == "POST":
        access_code = request.POST.get("access_code", "")

        if access_code:
            question.access_code_hash = hashlib.sha256(
                access_code.encode()
            ).hexdigest()

            # FIX to flaw 2: Use Django's password hashing instead.
            # question.access_code_hash = make_password(access_code)

            question.save()

            return HttpResponseRedirect(
                reverse("polls:check_access_code", args=(question.id,))
            )

    return render(
        request,
        "polls/set_access_code.html",
        {"question": question}
    )


def search_questions(request):
    search_term = request.GET.get("q", "")

    # FLAW 3: Injection (A03:2021)
    # Vulnerable: user input is inserted directly into SQL.
    sql = (
        "SELECT * FROM polls_question "
        f"WHERE question_text LIKE '%{search_term}%'"
    )

    questions = Question.objects.raw(sql)

    #FIX: Use Django ORM to parameterize the query.

    #questions = Question.objects.filter(
        #question_text__icontains=search_term
    #)

    return render(
        request,
        "polls/search.html",
        {
            "questions": questions,
            "search_term": search_term,
        }
    )

def home(request):
    questions = Question.objects.all().order_by("-pub_date")
    return render(request, "polls/home.html", {
        "questions": questions
    })