# Northbound Travel — admin redesign

The existing Django admin at /admin/ now uses a branded responsive overview and a shared orange/white admin stylesheet. All existing registered models, destination photo workflows and Django permission checks remain in place. No database schema changes are required for this redesign.

Superusers see database-derived counts of package, flight and hotel reservations, pending reservations, paid payment records, non-staff accounts, department record counts and recent reservations/visa applications. Paid payments are not a verified accounting revenue figure. Ordinary staff see only Django's permission-filtered registered models; global metrics are withheld. The management links use Django-generated URLs and Add links are shown only if permitted. This does not change existing booking status or inventory business rules.

Start the backend with START_BACKEND.bat (after completing the existing setup), then open http://127.0.0.1:8000/admin/. Use the existing superuser account or CREATE_ADMIN.bat to create one. Run `.venv\Scripts\python.exe manage.py test core.test_admin_dashboard` to verify authentication and dashboard visibility. Run VERIFY_ASSIGNMENT.bat for the broader project checks.

Validation: Python source compilation and ZIP integrity checks performed. Django dependencies are unavailable in the build environment; live rendering, database queries and automated Django tests must be verified locally. The previous project report is not updated and full teacher-rubric compliance remains unverified.
