from django.urls import path
from . import views

urlpatterns = [
    path("auth/register", views.register),
    path("auth/verify", views.verify_email),
    path("auth/login", views.login),
    path("auth/logout", views.logout),
    path("auth/me", views.me),
    path("applications", views.ApplicationListCreate.as_view()),
    path("applications/<int:pk>", views.ApplicationDetail.as_view()),
    path("applications/<int:pk>/documents/<str:field>", views.private_document),
    path("applications/<int:pk>/documents/<str:field>/restore", views.restore_private_document),
    path("applications/<int:pk>/receipts", views.receipt),
    path("applications/<int:pk>/receipts/verify", views.receipt_verify),
    path("applications/<int:pk>/completeness", views.completeness),
    path("applications/<int:pk>/information-requests", views.my_info_requests),
    path("reviews/<int:pk>/decision", views.review_decision),
    path("reviews/<int:pk>/information-requests", views.information_request),
    path("information-requests/<int:pk>/reply", views.information_reply),
    path("applications/<int:pk>/issue", views.permit_issue),
    path("permits/<int:pk>/extend", views.permit_extend),
    path("permits/<int:pk>/construction-start", views.construction_start),
    path("public/permits", views.public_register),
    path("director/metrics", views.director_metrics),
    path("notifications", views.notifications),
    path("admin/audit", views.audit_log),
]
