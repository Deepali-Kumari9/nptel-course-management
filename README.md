# NPTEL Course Registration & Management System

A Django + MySQL academic project with separate Student and Administrator workflows.

## Implemented modules

- Student registration, login/logout, profile editing and password change
- Course catalog with search and category/duration/status filters
- Course details and enrollment with unique registration reference
- Student registration history and eligible cancellation
- Admin dashboard with live database statistics
- Admin course CRUD (add, edit, delete; courses with enrollments are protected from deletion)
- Admin student directory and registration monitoring/status updates
- Django authentication, password hashing, CSRF protection and role-based access
- Sample course data command for demonstration

## Windows setup (PowerShell)

1. Install Python 3.11+ and MySQL Server.
2. Create a MySQL database named `nptel_db` (utf8mb4).
3. In the project folder, create a virtual environment if you do not already have one:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Create a `.env` file beside `manage.py` using `.env.example` as a template. Fill in your own MySQL username/password. Do not share or commit `.env`.

6. Apply migrations:

   ```powershell
   python manage.py migrate
   ```

7. Create the administrator account:

   ```powershell
   python manage.py createsuperuser
   ```

   Use this account on the **Administrator Login** page. It must be a Django staff/superuser account.

8. Add sample NPTEL courses:

   ```powershell
   python manage.py seed_demo_courses
   ```

9. Start the site:

   ```powershell
   python manage.py runserver
   ```

10. Open `http://127.0.0.1:8000/`.

## Main URLs

- Home: `/`
- Student registration: `/accounts/register/`
- Student login: `/accounts/login/`
- Administrator login: `/accounts/admin-login/`
- Course catalog: `/courses/`
- Student dashboard: `/dashboard/student/`
- Admin dashboard: `/dashboard/admin-panel/`
- Admin course management: `/courses/manage/all/`
- Admin student directory: `/registrations/manage/students/`
- Admin registrations: `/registrations/manage/all/`
- Django built-in admin: `/django-admin/`

## Important notes

- This project archive intentionally does not include `.env` or `.venv`. Keep your local `.env` and virtual environment when merging these source updates into your existing project.
- Do not delete your `.env` file. Keep the database credentials private.
- The course catalog starts empty until the administrator adds courses or `seed_demo_courses` is run.
- Course deletion is blocked when registrations exist; set the course status to Closed instead.
- Before public deployment, set `DEBUG=False`, use a new strong `SECRET_KEY`, configure production `ALLOWED_HOSTS`, HTTPS and secure database credentials.
