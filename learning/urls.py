from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("parcours/", views.roadmap, name="roadmap"),
    path("sujets/", views.subject_list, name="subject_list"),
    path("mon-espace/", views.my_space, name="my_space"),
    path("mon-espace/profil/", views.account_profile, name="account_profile"),
    path("mon-espace/securite/", views.account_security, name="account_security"),
    path("mon-espace/preferences/", views.account_preferences, name="account_preferences"),
    path("cookies/", views.cookies, name="cookies"),
    path("inscription/", views.signup, name="signup"),
    path("cohortes/<int:pk>/inscrire/", views.enroll, name="enroll"),
    path("lecons/<int:pk>/", views.lesson_detail, name="lesson"),
    path("sujets/<slug:slug>/", views.subject_detail, name="subject"),
    path("sujets/<slug:slug>/cours/<int:number>/", views.course_detail, name="course"),
    path("sujets/<slug:slug>/cours/<int:number>/quiz/", views.quiz, name="quiz"),
    path("projets/<int:pk>/", views.project_detail, name="project"),
    path("paiement/cours/<slug:slug>/<int:number>/", views.checkout, name="checkout"),
    path("paiement/pack/<slug:slug>/", views.checkout_pack, name="checkout_pack"),
    path("paiement/retour/", views.payment_return, name="payment_return"),
    path("paiement/webhook/", views.payment_webhook, name="payment_webhook"),
    path("paiement/<str:reference>/", views.payment_page, name="payment_page"),
]
