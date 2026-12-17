from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("doctors", views.DoctorViewSet)
router.register("specialties", views.SpecialtyViewSet)
router.register("appointments", views.AppointmentViewSet)

urlpatterns = router.urls
