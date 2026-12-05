
# Fichier : backend/tests/unit/test_models.py
# Description : Tests unitaires des 26 modÃ¨les SQLAlchemy de D-CARE

import pytest

from sqlalchemy import Enum, create_engine, inspect
from sqlalchemy.orm import configure_mappers
from sqlalchemy.pool import StaticPool

import app.models

from app.core.database import Base


# ============================================================
# 1. Liste des tables attendues
# ============================================================

EXPECTED_TABLES = {
    "users",
    "patients",
    "organizations",
    "professionals",
    "specialties",
    "professional_specialties",
    "organization_memberships",
    "patient_accounts",
    "care_relationships",
    "appointments",
    "consultations",
    "medical_records",
    "medical_histories",
    "medical_allergies",
    "medical_conditions",
    "vital_signs",
    "medical_documents",
    "medical_prescriptions",
    "medical_events",
    "prescription_items",
    "consultation_notes",
    "consultation_diagnoses",
    "treatments",
    "care_plans",
    "care_plan_items",
    "medical_referrals",
    "medical_events",
    "email_verification_tokens",
    "refresh_tokens",
    
}



# ============================================================
# 2. Configuration d'une base SQLite temporaire
# ============================================================

@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    yield engine

    engine.dispose()


@pytest.fixture
def test_database(test_engine):
    Base.metadata.create_all(bind=test_engine)

    yield test_engine

    Base.metadata.drop_all(bind=test_engine)


# ============================================================
# 3. Tests de chargement des modÃ¨les
# ============================================================

def test_all_models_are_imported():
    """VÃ©rifie que les 26 tables sont enregistrÃ©es."""

    actual_tables = set(Base.metadata.tables.keys())

    assert actual_tables == EXPECTED_TABLES

    assert len(actual_tables) == 28


def test_sqlalchemy_mappers_configuration():
    """VÃ©rifie la configuration des relations SQLAlchemy."""

    configure_mappers()


# ============================================================
# 4. Tests de structure des tables
# ============================================================

@pytest.mark.parametrize(
    "table_name",
    sorted(EXPECTED_TABLES),
)
def test_table_has_primary_key(table_name):
    """Chaque table doit possÃ©der une clÃ© primaire."""

    table = Base.metadata.tables[table_name]

    assert len(table.primary_key.columns) > 0


@pytest.mark.parametrize(
    "table_name",
    sorted(EXPECTED_TABLES),
)
def test_table_has_columns(table_name):
    """Chaque table doit possÃ©der au moins une colonne."""

    table = Base.metadata.tables[table_name]

    assert len(table.columns) > 0


@pytest.mark.parametrize(
    "table_name",
    sorted(EXPECTED_TABLES),
)
def test_table_foreign_keys_reference_existing_tables(table_name):
    """Les clÃ©s Ã©trangÃ¨res doivent rÃ©fÃ©rencer des tables existantes."""

    table = Base.metadata.tables[table_name]

    for foreign_key in table.foreign_keys:
        target_table = foreign_key.column.table.name

        assert target_table in EXPECTED_TABLES, (
            f"{table_name} rÃ©fÃ©rence une table inconnue : {target_table}"
        )


def test_all_foreign_keys_have_valid_columns():
    """VÃ©rifie que les colonnes rÃ©fÃ©rencÃ©es existent."""

    for table in Base.metadata.tables.values():
        for foreign_key in table.foreign_keys:
            assert foreign_key.parent is not None
            assert foreign_key.column is not None


# ============================================================
# 5. Tests des contraintes d'intÃ©gritÃ©
# ============================================================

def test_unique_constraints_are_defined():
    """VÃ©rifie que les contraintes uniques attendues existent."""

    expected_unique_columns = {
        "users": {"email"},
        "patients": {"medical_record_number"},
        "organizations": {"registration_number"},
        "professionals": {"professional_number", "user_id"},
        "specialties": {"code", "name"},
        "medical_records": {"patient_id", "record_number"},
        "medical_prescriptions": {"prescription_number"},
    }

    for table_name, expected_columns in expected_unique_columns.items():
        table = Base.metadata.tables[table_name]

        unique_columns = {
            column.name
            for column in table.columns
            if column.unique
        }

        unique_constraints = {
            column.name
            for constraint in table.constraints
            if constraint.__class__.__name__ == "UniqueConstraint"
            for column in constraint.columns
        }

        all_unique_columns = unique_columns | unique_constraints

        for column_name in expected_columns:
            assert column_name in all_unique_columns, (
                f"Contrainte unique absente : {table_name}.{column_name}"
            )


def test_enum_columns_have_values():
    """VÃ©rifie que les colonnes Enum possÃ¨dent des valeurs."""

    enum_columns_found = 0

    for table in Base.metadata.tables.values():
        for column in table.columns:
            if isinstance(column.type, Enum):
                enum_columns_found += 1

                assert column.type.enums, (
                    f"Enum sans valeur : {table.name}.{column.name}"
                )

                assert len(column.type.enums) == len(
                    set(column.type.enums)
                ), (
                    f"Valeurs Enum dupliquÃ©es : {table.name}.{column.name}"
                )

    assert enum_columns_found > 0


# ============================================================
# 6. Tests de crÃ©ation rÃ©elle des tables
# ============================================================

def test_all_tables_can_be_created(test_database):
    """VÃ©rifie que SQLite peut crÃ©er toutes les tables."""

    inspector = inspect(test_database)

    actual_tables = set(inspector.get_table_names())

    assert EXPECTED_TABLES.issubset(actual_tables)


def test_created_tables_have_primary_keys(test_database):
    """VÃ©rifie les clÃ©s primaires dans la base crÃ©Ã©e."""

    inspector = inspect(test_database)

    for table_name in EXPECTED_TABLES:
        primary_key = inspector.get_pk_constraint(table_name)

        assert primary_key["constrained_columns"], (
            f"ClÃ© primaire absente dans {table_name}"
        )


def test_created_tables_have_valid_foreign_keys(test_database):
    """VÃ©rifie les clÃ©s Ã©trangÃ¨res rÃ©ellement crÃ©Ã©es."""

    inspector = inspect(test_database)

    for table_name in EXPECTED_TABLES:
        foreign_keys = inspector.get_foreign_keys(table_name)

        for foreign_key in foreign_keys:
            assert foreign_key["referred_table"] in EXPECTED_TABLES

            assert foreign_key["constrained_columns"]

            assert foreign_key["referred_columns"]


# ============================================================
# 7. Tests des index
# ============================================================

def test_declared_indexes_are_valid():
    """VÃ©rifie la cohÃ©rence des index dÃ©clarÃ©s."""

    for table in Base.metadata.tables.values():
        for index in table.indexes:
            assert index.columns

            for column in index.columns:
                assert column.name in table.columns


def test_created_indexes_exist(test_database):
    """VÃ©rifie que les index sont crÃ©Ã©s dans SQLite."""

    inspector = inspect(test_database)

    for table in Base.metadata.tables.values():
        actual_indexes = {
            index["name"]
            for index in inspector.get_indexes(table.name)
        }

        for declared_index in table.indexes:
            assert declared_index.name in actual_indexes


# ============================================================
# 8. Tests des relations mÃ©tier essentielles
# ============================================================

def test_patient_account_references_patient_and_user():
    table = Base.metadata.tables["patient_accounts"]

    references = {
        foreign_key.target_fullname
        for foreign_key in table.foreign_keys
    }

    assert "patients.id" in references
    assert "users.id" in references


def test_professional_references_user():
    table = Base.metadata.tables["professionals"]

    references = {
        foreign_key.target_fullname
        for foreign_key in table.foreign_keys
    }

    assert "users.id" in references


def test_medical_record_references_patient():
    table = Base.metadata.tables["medical_records"]

    references = {
        foreign_key.target_fullname
        for foreign_key in table.foreign_keys
    }

    assert "patients.id" in references


def test_consultation_references_patient_and_professional():
    table = Base.metadata.tables["consultations"]

    references = {
        foreign_key.target_fullname
        for foreign_key in table.foreign_keys
    }

    assert "patients.id" in references
    assert "professionals.id" in references


def test_medical_documents_reference_medical_record():
    table = Base.metadata.tables["medical_documents"]

    references = {
        foreign_key.target_fullname
        for foreign_key in table.foreign_keys
    }

    assert "medical_records.id" in references


def test_prescription_items_reference_prescriptions():
    table = Base.metadata.tables["prescription_items"]

    references = {
        foreign_key.target_fullname
        for foreign_key in table.foreign_keys
    }

    assert "medical_prescriptions.id" in references


def test_care_plan_items_reference_care_plans():
    table = Base.metadata.tables["care_plan_items"]

    references = {
        foreign_key.target_fullname
        for foreign_key in table.foreign_keys
    }

    assert "care_plans.id" in references


# ============================================================
# 9. Test final de cohÃ©rence
# ============================================================

def test_complete_model_metadata():
    """VÃ©rifie la cohÃ©rence gÃ©nÃ©rale des mÃ©tadonnÃ©es."""

    configure_mappers()

    assert len(Base.metadata.tables) == 28

    for table in Base.metadata.tables.values():
        assert table.name
        assert len(table.columns) > 0
        assert len(table.primary_key.columns) > 0



