from django.urls import path

from .views import (
    FormListCreateView,
    FormDetailView,
    FormWorkflowView,
    FormHistoryView,
    DashboardView,
)

urlpatterns = [
    path('', FormListCreateView.as_view(), name='form-list-create'),

    path('dashboard/', DashboardView.as_view(), name='dashboard'),

    path('<int:pk>/', FormDetailView.as_view(), name='form-detail'),

    path(
        '<int:pk>/workflow/',
        FormWorkflowView.as_view(),
        name='form-workflow'
    ),

    path(
        '<int:pk>/history/',
        FormHistoryView.as_view(),
        name='form-history'
    ),
]