from django.urls import path

# Auth views
from auth_core.views.auth import (
    RegisterView,
    LoginView,
    LogoutView,
    ProfileView,
)

# Role views
from auth_core.views.roles import (
    RoleListCreateView,
    RoleDetailView,
)

# Business Element views
from auth_core.views.business_elements import (
    BusinessElementListCreateView,
    BusinessElementDetailView,
)

# Access Rule views
from auth_core.views.access_rules import (
    AccessRuleListCreateView,
    AccessRuleDetailView,
)

# Products
from auth_core.views.products import ProductListCreateView, ProductDetailView


urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/profile/", ProfileView.as_view(), name="auth-profile"),
    path("access/roles/", RoleListCreateView.as_view(), name="roles-list-create"),
    path("access/roles/<int:id>/", RoleDetailView.as_view(), name="roles-detail"),
    path(
        "access/elements/",
        BusinessElementListCreateView.as_view(),
        name="elements-list-create",
    ),
    path(
        "access/elements/<int:id>/",
        BusinessElementDetailView.as_view(),
        name="elements-detail",
    ),
    path("access/rules/", AccessRuleListCreateView.as_view(), name="rules-list-create"),
    path("access/rules/<int:id>/", AccessRuleDetailView.as_view(), name="rules-detail"),
    path("products/", ProductListCreateView.as_view(), name="products-list-create"),
    path("products/<int:id>/", ProductDetailView.as_view(), name="products-detail"),
]
