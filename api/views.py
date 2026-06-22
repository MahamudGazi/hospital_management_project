from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter

from django_filters.rest_framework import DjangoFilterBackend

from .models import (
    User,
    Department,
    Doctor,
    Patient,
    Appointment,
    Medicine,
    Prescription,
    Bill
)

from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    DepartmentSerializer,
    DoctorSerializer,
    PatientSerializer,
    AppointmentSerializer,
    MedicineSerializer,
    PrescriptionSerializer,
    PrescriptionCreateSerializer,
    BillSerializer
)



class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):

        if request.method in permissions.SAFE_METHODS:
            return True

        return (
            request.user.is_authenticated and
            (
                request.user.is_superuser or
                request.user.role == 'admin'
            )
        )


class IsDoctor(permissions.BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'doctor'
        )


class UserViewSet(viewsets.ModelViewSet):

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminOrReadOnly]

    @action(
        detail=False,
        methods=['post'],
        permission_classes=[permissions.AllowAny]
    )
    def register(self, request):

        serializer = UserRegistrationSerializer(
            data=request.data
        )

        if serializer.is_valid():

            user = serializer.save()

            if user.role == 'doctor':

                department = Department.objects.first()

                if department:
                    Doctor.objects.create(
                        user=user,
                        department=department,
                        specialization='General',
                        phone=user.phone or '',
                        experience=0,
                        is_available=True
                    )

            elif user.role == 'patient':

                Patient.objects.create(
                    user=user,
                    age=0,
                    gender='Other',
                    blood_group='O+',
                    address='',
                    phone=user.phone or ''
                )

            return Response(
                {
                    'message': 'User registered successfully',
                    'user_id': user.id
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class DepartmentViewSet(viewsets.ModelViewSet):

    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminOrReadOnly]

class DoctorViewSet(viewsets.ModelViewSet):

    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer

    filter_backends = [DjangoFilterBackend]

    filterset_fields = [
        'department',
        'is_available',
        'specialization'
    ]

    @action(detail=False, methods=['get'])
    def available(self, request):

        doctors = Doctor.objects.filter(
            is_available=True
        )

        serializer = self.get_serializer(
            doctors,
            many=True
        )

        return Response(serializer.data)

class PatientViewSet(viewsets.ModelViewSet):

    queryset = Patient.objects.all()
    serializer_class = PatientSerializer

    def get_queryset(self):

        user = self.request.user

        if (
            user.is_authenticated and
            user.role == 'patient'
        ):
            return Patient.objects.filter(
                user=user
            )

        return Patient.objects.all()

class AppointmentViewSet(viewsets.ModelViewSet):

    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer

    filter_backends = [DjangoFilterBackend]

    filterset_fields = [
        'patient',
        'doctor',
        'status',
        'appointment_date'
    ]

    def get_queryset(self):

        queryset = super().get_queryset()

        user = self.request.user

        if (
            user.is_authenticated and
            user.role == 'patient'
        ):
            try:
                patient = Patient.objects.get(
                    user=user
                )

                return queryset.filter(
                    patient=patient
                )

            except Patient.DoesNotExist:
                return queryset.none()

        return queryset

    @action(
        detail=True,
        methods=['patch']
    )
    def cancel(self, request, pk=None):

        appointment = self.get_object()

        appointment.status = 'cancelled'
        appointment.save()

        return Response(
            {
                'message':
                'Appointment cancelled successfully'
            }
        )

class MedicineViewSet(viewsets.ModelViewSet):

    queryset = Medicine.objects.all()
    serializer_class = MedicineSerializer

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter
    ]

    filterset_fields = ['name']

    search_fields = ['name']

class PrescriptionViewSet(viewsets.ModelViewSet):

    queryset = Prescription.objects.all()
    serializer_class = PrescriptionSerializer

    @action(
        detail=False,
        methods=['post'],
        permission_classes=[IsDoctor]
    )
    def create_with_medicines(
        self,
        request
    ):

        serializer = PrescriptionCreateSerializer(
            data=request.data
        )

        if serializer.is_valid():

            prescription = serializer.save()

            return Response(
                PrescriptionSerializer(
                    prescription
                ).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class BillViewSet(viewsets.ModelViewSet):

    queryset = Bill.objects.all()
    serializer_class = BillSerializer

    filter_backends = [DjangoFilterBackend]

    filterset_fields = [
        'patient',
        'paid'
    ]

    @action(
        detail=True,
        methods=['post']
    )
    def mark_paid(self, request, pk=None):

        if request.user.role not in [
            'admin',
            'receptionist'
        ]:
            return Response(
                {
                    'error':
                    'Permission denied'
                },
                status=status.HTTP_403_FORBIDDEN
            )

        bill = self.get_object()

        bill.paid = True
        bill.save()

        return Response(
            {
                'status':
                'Bill marked as paid'
            }
        )