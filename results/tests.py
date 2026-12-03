from django.test import TestCase
from django.urls import reverse

from .models import Semester, Student


class ResultsPortalViewTests(TestCase):
    def setUp(self):
        self.semester = Semester.objects.create(name='I B.Tech I Sem', regulation='R20')

    def test_home_page_loads(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.semester.name)

    def test_semester_result_page_loads(self):
        response = self.client.get(reverse('check_result', args=[self.semester.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.semester.name)

    def test_unknown_semester_returns_404(self):
        response = self.client.get(reverse('check_result', args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_pdf_download_requires_successful_result_lookup(self):
        student = Student.objects.create(roll_number='TEST001', branch='CSE')
        response = self.client.get(reverse('download_pdf', args=[student.roll_number, self.semester.id]))
        self.assertEqual(response.status_code, 403)
