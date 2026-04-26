from django.urls import path
from . import views

urlpatterns = [
    # Chatbot
    path("chat/",                         views.ChatView.as_view(),          name="chat"),

    # FAQs
    path("faqs/",                         views.FAQListView.as_view(),        name="faq_list"),
    path("faqs/add/",                     views.AddFAQView.as_view(),         name="faq_add"),
    path("faqs/<str:faq_id>/",            views.DeleteFAQView.as_view(),      name="faq_delete"),

    # Unanswered queries
    path("unanswered/",                   views.UnansweredListView.as_view(), name="unanswered_list"),
    path("unanswered/<str:query_id>/resolve/", views.ResolveQueryView.as_view(), name="resolve_query"),

    # Dev helper
    path("seed/",                         views.SeedFAQsView.as_view(),       name="seed_faqs"),
]
