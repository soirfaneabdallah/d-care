
# Fichier : backend/tests/unit/test_organizations.py

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from datetime import datetime, timezone

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from fastapi.testclient import TestClient

from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app as fastapi_app

from app.models import (
    User,
    UserStatus,
    Professional,
    ProfessionalStatus,
    Organization,
    OrganizationStatus,
    OrganizationType,
    MembershipStatus,
    OrganizationRole,
)

from app.api.v1.endpoints import organizations as organizations_endpoint


# ---------------------------------------------------------------------
# Fixture principale
# ---------------------------------------------------------------------

@pytest.fixture
def organization_test_context(monkeypatch):

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db

    db = TestingSessionLocal()

    user = User(
        email="organization-test@example.com",
        password_hash=hash_password("TestPassword123!"),
        first_name="Test",
        last_name="Professional",
        status=UserStatus.ACTIVE,
        is_email_verified=True,
    )

    db.add(user)
    db.flush()

    professional = Professional(
        user_id=user.id,
        professional_number="PRO-ORG-TEST-001",
        profession="GENERAL_PRACTITIONER",
        verification_status=ProfessionalStatus.ACTIVE,
    )

    db.add(professional)
    db.commit()

    user_id = user.id
    professional_id = professional.id

    monkeypatch.setattr(
        organizations_endpoint,
        "decode_token",
        lambda token, *args, **kwargs: {
            "sub": user_id,
            "type": "access",
        },
    )

    client = TestClient(fastapi_app)

    yield {
        "client": client,
        "db": db,
        "user": user,
        "professional": professional,
        "user_id": user_id,
        "professional_id": professional_id,
        "session_factory": TestingSessionLocal,
    }

    client.close()
    db.close()

    fastapi_app.dependency_overrides.clear()

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

def organization_payload():
    return {
        "name": "Centre médical de test",
        "organization_type": list(OrganizationType)[0].value,
        "registration_number": "ORG-TEST-001",
        "email": "contact@centre-test.com",
        "phone_number": "+2693210000",
        "address": "Moroni",
        "city": "Moroni",
        "country": "Comores",
    }


def create_organization(context):
    """
    Crée une organisation et l'active pour les tests nécessitant
    une organisation acceptant les demandes d'adhésion.
    """

    client = context["client"]
    db = context["db"]
    headers = {"Authorization": "Bearer test-access-token"}

    response = client.post(
        "/api/v1/organizations",
        headers=headers,
        json=organization_payload(),
    )

    if response.status_code != 201:
        return response

    organization_id = response.json()["id"]

    db.expire_all()

    organization = db.get(Organization, organization_id)

    assert organization is not None

    organization.status = OrganizationStatus.ACTIVE
    organization.is_active = True

    db.commit()
    db.expire_all()

    return response


# ---------------------------------------------------------------------
# Tests de création et de consultation
# ---------------------------------------------------------------------

def test_organization_can_be_created(organization_test_context):

    context = organization_test_context
    client = context["client"]
    headers = {"Authorization": "Bearer test-access-token"}

    response = client.post(
        "/api/v1/organizations",
        headers=headers,
        json=organization_payload(),
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["id"] is not None
    assert data["name"] == "Centre médical de test"
    assert data["city"] == "Moroni"
    assert data["country"] == "Comores"


def test_organization_list_returns_created_organizations(
    organization_test_context,
):

    context = organization_test_context
    client = context["client"]
    headers = {"Authorization": "Bearer test-access-token"}

    create_response = create_organization(context)

    assert create_response.status_code == 201, create_response.text

    response = client.get(
        "/api/v1/organizations",
        headers=headers,
    )

    assert response.status_code == 200, response.text
    assert len(response.json()) == 1


def test_organization_can_be_retrieved_by_id(
    organization_test_context,
):

    context = organization_test_context
    client = context["client"]
    headers = {"Authorization": "Bearer test-access-token"}

    create_response = create_organization(context)

    assert create_response.status_code == 201, create_response.text

    organization_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/organizations/{organization_id}",
        headers=headers,
    )

    assert response.status_code == 200, response.text
    assert response.json()["id"] == organization_id


def test_unknown_organization_returns_404(
    organization_test_context,
):

    context = organization_test_context
    client = context["client"]
    headers = {"Authorization": "Bearer test-access-token"}

    response = client.get(
        "/api/v1/organizations/unknown-organization-id",
        headers=headers,
    )

    assert response.status_code == 404


# ---------------------------------------------------------------------
# Tests de modification des organisations
# ---------------------------------------------------------------------

def test_organization_can_be_updated(
    organization_test_context,
):

    context = organization_test_context
    client = context["client"]
    headers = {"Authorization": "Bearer test-access-token"}

    create_response = create_organization(context)

    assert create_response.status_code == 201, create_response.text

    organization_id = create_response.json()["id"]

    response = client.put(
        f"/api/v1/organizations/{organization_id}",
        headers=headers,
        json={
            "name": "Centre médical modifié",
            "city": "Mutsamudu",
        },
    )

    assert response.status_code == 200, response.text
    assert response.json()["name"] == "Centre médical modifié"
    assert response.json()["city"] == "Mutsamudu"


def test_organization_status_can_be_updated(
    organization_test_context,
):

    context = organization_test_context
    client = context["client"]
    headers = {"Authorization": "Bearer test-access-token"}

    create_response = create_organization(context)

    assert create_response.status_code == 201, create_response.text

    organization_id = create_response.json()["id"]

    target_status = next(
        (
            item
            for item in OrganizationStatus
            if item != OrganizationStatus.ACTIVE
        ),
        None,
    )

    if target_status is None:
        pytest.skip(
            "Aucun autre statut d'organisation n'est défini."
        )

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/status",
        headers=headers,
        json={
            "status": target_status.value,
        },
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == target_status.value


# ---------------------------------------------------------------------
# Tests de gestion des adhésions
# ---------------------------------------------------------------------

def test_professional_can_request_organization_membership(
    organization_test_context,
):

    context = organization_test_context
    client = context["client"]
    professional_id = context["professional_id"]

    headers = {"Authorization": "Bearer test-access-token"}

    create_response = create_organization(context)

    assert create_response.status_code == 201, create_response.text

    organization_id = create_response.json()["id"]

    response = client.post(
        "/api/v1/organizations/memberships",
        headers=headers,
        json={
            "professional_id": professional_id,
            "organization_id": organization_id,
            "role": list(OrganizationRole)[0].value,
        },
    )

    assert response.status_code == 201, response.text
    assert response.json()["professional_id"] == professional_id
    assert response.json()["organization_id"] == organization_id
    assert response.json()["status"] == MembershipStatus.PENDING.value


def test_professional_cannot_request_membership_for_another_professional(
    organization_test_context,
):

    context = organization_test_context
    client = context["client"]
    headers = {"Authorization": "Bearer test-access-token"}

    create_response = create_organization(context)

    assert create_response.status_code == 201, create_response.text

    organization_id = create_response.json()["id"]

    response = client.post(
        "/api/v1/organizations/memberships",
        headers=headers,
        json={
            "professional_id": "another-professional-id",
            "organization_id": organization_id,
            "role": list(OrganizationRole)[0].value,
        },
    )

    assert response.status_code == 403, response.text


def test_professional_can_list_own_memberships(
    organization_test_context,
):

    context = organization_test_context
    client = context["client"]
    professional_id = context["professional_id"]

    headers = {"Authorization": "Bearer test-access-token"}

    create_response = create_organization(context)

    assert create_response.status_code == 201, create_response.text

    organization_id = create_response.json()["id"]

    membership_response = client.post(
        "/api/v1/organizations/memberships",
        headers=headers,
        json={
            "professional_id": professional_id,
            "organization_id": organization_id,
            "role": list(OrganizationRole)[0].value,
        },
    )

    assert membership_response.status_code == 201, membership_response.text

    response = client.get(
        "/api/v1/organizations/memberships/me",
        headers=headers,
    )

    assert response.status_code == 200, response.text
    assert len(response.json()) == 1


def test_professional_can_update_own_pending_membership(
    organization_test_context,
):

    context = organization_test_context
    client = context["client"]
    professional_id = context["professional_id"]

    headers = {"Authorization": "Bearer test-access-token"}

    create_response = create_organization(context)

    assert create_response.status_code == 201, create_response.text

    organization_id = create_response.json()["id"]

    membership_response = client.post(
        "/api/v1/organizations/memberships",
        headers=headers,
        json={
            "professional_id": professional_id,
            "organization_id": organization_id,
            "role": list(OrganizationRole)[0].value,
        },
    )

    assert membership_response.status_code == 201, membership_response.text

    membership_id = membership_response.json()["id"]

    new_start_date = datetime.now(timezone.utc).isoformat()

    response = client.patch(
        f"/api/v1/organizations/memberships/{membership_id}",
        headers=headers,
        json={
            "starts_at": new_start_date,
        },
    )

    assert response.status_code == 200, response.text


def test_professional_can_end_own_membership(
    organization_test_context,
):
    context = organization_test_context
    client = context["client"]
    professional_id = context["professional_id"]

    headers = {"Authorization": "Bearer test-access-token"}

    create_response = create_organization(context)
    assert create_response.status_code == 201, create_response.text

    organization_id = create_response.json()["id"]

    membership_response = client.post(
        "/api/v1/organizations/memberships",
        headers=headers,
        json={
            "professional_id": professional_id,
            "organization_id": organization_id,
            "role": list(OrganizationRole)[0].value,
        },
    )

    assert membership_response.status_code == 201, membership_response.text

    membership_id = membership_response.json()["id"]

    response = client.patch(
        f"/api/v1/organizations/memberships/{membership_id}/status",
        headers=headers,
        json={
            "status": MembershipStatus.ENDED.value,
        },
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == MembershipStatus.ENDED.value
    assert response.json()["ends_at"] is not None



# ---------------------------------------------------------------------
# Tests de sécurité
# ---------------------------------------------------------------------

def test_unauthenticated_user_cannot_access_organizations(
    organization_test_context,
):

    client = organization_test_context["client"]

    response = client.get("/api/v1/organizations")

    assert response.status_code == 401
