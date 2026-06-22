from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse

from .models import (
    User,
    Department,
    Doctor,
    Patient,
    Appointment
)


class AuthenticationTests(APITestCase):

    def test_user_registration(self):

        url = '/api/users/register/'

        data = {
            "username": "patient1",
            "email": "patient1@test.com",
            "password": "Password123",
            "role": "patient"
        }

        response = self.client.post(url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    def test_jwt_login(self):

        User.objects.create_user(
            username='admin',
            password='Password123'
        )

        response = self.client.post(
            '/api/token/',
            {
                'username': 'admin',
                'password': 'Password123'
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn('access', response.data)


class AppointmentTests(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='doctor1',
            password='Password123',
            role='doctor'
        )

        self.department = Department.objects.create(
            name='Cardiology'
        )

        self.doctor = Doctor.objects.create(
            user=self.user,
            department=self.department,
            specialization='Heart'
        )

    def test_doctor_created(self):

        self.assertEqual(
            Doctor.objects.count(),
            1
        )


class DepartmentTests(APITestCase):

    def test_create_department(self):

        Department.objects.create(
            name='Neurology'
        )

        self.assertEqual(
            Department.objects.count(),
            1
        )