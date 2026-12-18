from rest_framework import generics
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers
from rest_framework.permissions import IsAdminUser

from .workflow import change_form_status
from .models import OfficeForm, FormHistory
from .serializers import OfficeFormSerializer, FormHistorySerializer


class FormListCreateView(generics.ListCreateAPIView):
    serializer_class = OfficeFormSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        queryset = OfficeForm.objects.all()

        status_filter = self.request.query_params.get('status')
        search = self.request.query_params.get('search')

        if status_filter:
            queryset = queryset.filter(status=status_filter)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(content__icontains=search)
            )

        return queryset

class FormDetailView(generics.RetrieveUpdateAPIView):
    queryset = OfficeForm.objects.all()
    serializer_class = OfficeFormSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]



class FormWorkflowSerializer(serializers.Serializer):
    action = serializers.ChoiceField(
        choices=[
            'review',
            'inquiry',
            'approve',
            'reject',
            'send',
        ]
    )

    description = serializers.CharField(
        required=False,
        allow_blank=True
    )


class FormWorkflowView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        serializer = FormWorkflowSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        form = change_form_status(
            form_id=pk,
            user=request.user,
            action=serializer.validated_data['action'],
            description=serializer.validated_data.get('description', '')
        )

        return Response(
            OfficeFormSerializer(
                form,
                context={'request': request}
            ).data,
            status=status.HTTP_200_OK
        )

class FormHistoryView(ListAPIView):
    serializer_class = FormHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        form = get_object_or_404(
            OfficeForm,
            pk=self.kwargs['pk']
        )

        return FormHistory.objects.filter(
            form=form
        ).select_related('actor')


class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        stats = OfficeForm.objects.aggregate(
            total=Count('id'),

            received=Count(
                'id',
                filter=Q(status=OfficeForm.Status.RECEIVED)
            ),

            reviewed=Count(
                'id',
                filter=Q(status=OfficeForm.Status.REVIEWED)
            ),

            inquiry=Count(
                'id',
                filter=Q(status=OfficeForm.Status.INQUIRY)
            ),

            approved=Count(
                'id',
                filter=Q(status=OfficeForm.Status.APPROVED)
            ),

            sent=Count(
                'id',
                filter=Q(status=OfficeForm.Status.SENT)
            ),

            rejected=Count(
                'id',
                filter=Q(status=OfficeForm.Status.REJECTED)
            ),
        )

        return Response(stats)

