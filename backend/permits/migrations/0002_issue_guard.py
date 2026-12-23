from django.db import migrations


def enable_issue_guard(apps, schema_editor):
    # SQLite used only for local unit tests; PostgreSQL is the sponsor's database.
    if schema_editor.connection.vendor != "postgresql":
        return
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("""
            CREATE OR REPLACE FUNCTION munipermit_permit_issue_guard()
            RETURNS TRIGGER LANGUAGE plpgsql AS $func$
            DECLARE
                total_reviews integer;
                allowed_reviews integer;
                application_state varchar(24);
            BEGIN
                SELECT status INTO application_state
                  FROM permits_application WHERE id = NEW.application_id FOR UPDATE;
                IF application_state IS DISTINCT FROM 'in_review' THEN
                    RAISE EXCEPTION 'Permit issuance requires application in review' USING ERRCODE = '23514';
                END IF;
                SELECT COUNT(*), COUNT(*) FILTER (WHERE decision IN ('approved', 'conditional'))
                  INTO total_reviews, allowed_reviews
                  FROM permits_departmentreview
                 WHERE application_id = NEW.application_id;
                IF total_reviews <> 3 OR allowed_reviews <> 3 OR
                   NOT EXISTS(SELECT 1 FROM permits_departmentreview
                              WHERE application_id = NEW.application_id AND department = 'zoning' AND decision IN ('approved','conditional')) OR
                   NOT EXISTS(SELECT 1 FROM permits_departmentreview
                              WHERE application_id = NEW.application_id AND department = 'structural' AND decision IN ('approved','conditional')) OR
                   NOT EXISTS(SELECT 1 FROM permits_departmentreview
                              WHERE application_id = NEW.application_id AND department = 'fire' AND decision IN ('approved','conditional')) THEN
                    RAISE EXCEPTION 'All three independent departmental approvals are required' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $func$;
        """)
        cursor.execute("""
            CREATE TRIGGER munipermit_permit_issue_check
            BEFORE INSERT ON permits_permit
            FOR EACH ROW EXECUTE FUNCTION munipermit_permit_issue_guard();
        """)


def disable_issue_guard(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("DROP TRIGGER IF EXISTS munipermit_permit_issue_check ON permits_permit;")
        cursor.execute("DROP FUNCTION IF EXISTS munipermit_permit_issue_guard();")


class Migration(migrations.Migration):
    dependencies = [("permits", "0001_initial")]
    operations = [migrations.RunPython(enable_issue_guard, disable_issue_guard)]
