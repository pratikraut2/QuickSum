from django.urls import path
from .views import SummarizeTextAPIView, SummarizePDFAPIView, SummarizeReviewAPIView

urlpatterns = [
    path('summarize/text/', SummarizeTextAPIView.as_view(), name='summarize-text'),
    path('summarize/pdf/', SummarizePDFAPIView.as_view(), name='summarize-pdf'),
    path('summarize/reviews/', SummarizeReviewAPIView.as_view(), name='summarize-review'),
]

