from rest_framework import serializers
from .models import (
    User,
    Department,
    Doctor,
    Patient,
    Appointment,
    Prescription,
    PrescriptionMedicine,
    Medicine,
    Bill
)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'role',
            'phone',
            'date_joined'
        ]
        extra_kwargs = {
            'password': {'write_only': True}
        }

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password',
            'first_name',
            'last_name',
            'role',
            'phone'
        ]

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )
        return value

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            role=validated_data.get('role', 'patient'),
            phone=validated_data.get('phone', '')
        )

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'

class DoctorSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    department = DepartmentSerializer(read_only=True)

    class Meta:
        model = Doctor
        fields = '__all__'

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = '__all__'

class AppointmentSerializer(serializers.ModelSerializer):
    doctor = DoctorSerializer(read_only=True)
    patient = PatientSerializer(read_only=True)

    doctor_id = serializers.PrimaryKeyRelatedField(
        queryset=Doctor.objects.all(),
        source='doctor',
        write_only=True
    )

    patient_id = serializers.PrimaryKeyRelatedField(
        queryset=Patient.objects.all(),
        source='patient',
        write_only=True
    )

    class Meta:
        model = Appointment
        fields = '__all__'
        read_only_fields = ['created_at']

    def validate(self, attrs):
        doctor = attrs.get('doctor')
        appointment_date = attrs.get('appointment_date')

        if self.instance:
            exists = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appointment_date
            ).exclude(id=self.instance.id).exists()
        else:
            exists = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appointment_date
            ).exists()

        if exists:
            raise serializers.ValidationError(
                "Doctor already has an appointment at this time."
            )

        return attrs

class MedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = '__all__'

class PrescriptionMedicineSerializer(serializers.ModelSerializer):
    medicine = MedicineSerializer(read_only=True)

    medicine_id = serializers.PrimaryKeyRelatedField(
        queryset=Medicine.objects.all(),
        source='medicine',
        write_only=True
    )

    class Meta:
        model = PrescriptionMedicine
        fields = [
            'id',
            'medicine',
            'medicine_id',
            'dosage',
            'duration'
        ]

class PrescriptionSerializer(serializers.ModelSerializer):
    appointment = AppointmentSerializer(read_only=True)

    appointment_id = serializers.PrimaryKeyRelatedField(
        queryset=Appointment.objects.all(),
        source='appointment',
        write_only=True
    )

    medicines = PrescriptionMedicineSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Prescription
        fields = [
            'id',
            'appointment',
            'appointment_id',
            'diagnosis',
            'notes',
            'created_at',
            'medicines'
        ]

class PrescriptionCreateSerializer(serializers.ModelSerializer):
    medicines = PrescriptionMedicineSerializer(
        many=True,
        write_only=True
    )

    class Meta:
        model = Prescription
        fields = [
            'appointment',
            'diagnosis',
            'notes',
            'medicines'
        ]

    def validate_appointment(self, value):
        if Prescription.objects.filter(
            appointment=value
        ).exists():
            raise serializers.ValidationError(
                "Prescription already exists for this appointment."
            )
        return value

    def create(self, validated_data):
        medicines_data = validated_data.pop('medicines')

        prescription = Prescription.objects.create(
            **validated_data
        )

        for medicine_data in medicines_data:
            PrescriptionMedicine.objects.create(
                prescription=prescription,
                **medicine_data
            )

        return prescription

class BillSerializer(serializers.ModelSerializer):

    class Meta:
        model = Bill
        fields = '__all__'
        read_only_fields = ['created_at']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Amount must be greater than zero."
            )
        return value