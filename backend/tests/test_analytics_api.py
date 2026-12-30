import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.analytics.models import Notification
from apps.analytics.services import notify_user

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
DASHBOARD_URL = "/api/v1/merchants/me/dashboard"
ADMIN_ANALYTICS_URL = "/api/v1/admin/analytics"
NOTIFICATIONS_URL = "/api/v1/notifications"


def authed_client(email):
    user = User.objects.create_user(email=email, password="correct-horse-battery")
    client = APIClient()
    client.force_authenticate(user=user)
    return client, user


def test_notification_list_mark_read_and_isolation():
    client_a, user_a = authed_client("notif-a@example.com")
    client_b, user_b = authed_client("notif-b@example.com")
    notify_user(
        user=user_a,
        notification_type=Notification.Type.SYSTEM,
        title="Hello A",
        body="First",
    )
    notify_user(
        user=user_a,
        notification_type=Notification.Type.SYSTEM,
        title="Second A",
    )
    notify_user(
        user=user_b,
        notification_type=Notification.Type.SYSTEM,
        title="Hello B",
    )

    listing = client_a.get(NOTIFICATIONS_URL)
    assert listing.status_code == 200
    assert len(listing.data["results"]) == 2

    unread = client_a.get(f"{NOTIFICATIONS_URL}?unread=1")
    assert len(unread.data["results"]) == 2

    notification_id = listing.data["results"][0]["id"]
    marked = client_a.post(f"{NOTIFICATIONS_URL}/{notification_id}/read")
    assert marked.status_code == 200
    assert marked.data["read_at"] is not None

    other = client_b.post(f"{NOTIFICATIONS_URL}/{notification_id}/read")
    assert other.status_code == 404

    read_all = client_a.post(f"{NOTIFICATIONS_URL}/read-all")
    assert read_all.status_code == 200
    assert read_all.data["marked_read"] == 1
    assert client_a.get(f"{NOTIFICATIONS_URL}?unread=1").data["results"] == []


def test_merchant_dashboard_and_admin_analytics():
    owner_client = APIClient()
    owner_client.post(
        SIGNUP_URL,
        {
            "business_name": "Stats Shop",
            "slug": "stats-shop",
            "owner_email": "stats-owner@example.com",
            "owner_password": "correct-horse-battery",
        },
        format="json",
    )
    owner_client.force_authenticate(user=User.objects.get(email="stats-owner@example.com"))

    dashboard = owner_client.get(DASHBOARD_URL)
    assert dashboard.status_code == 200
    stats = dashboard.data["stats"]
    assert stats["total_cards"] == 0
    assert stats["active_programs"] == 0

    assert owner_client.get(ADMIN_ANALYTICS_URL).status_code == 403

    admin = User.objects.create_superuser(
        email="stats-admin@example.com", password="correct-horse-battery"
    )
    admin_client = APIClient()
    admin_client.force_authenticate(user=admin)
    analytics = admin_client.get(ADMIN_ANALYTICS_URL)
    assert analytics.status_code == 200
    assert analytics.data["stats"]["merchants_total"] == 1
    assert analytics.data["stats"]["merchants_pending"] == 1
