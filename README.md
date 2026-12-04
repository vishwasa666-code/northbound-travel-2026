# TPMS Travel Agency and Tour Package Booking System

Vishwas A · 24UG00245 · BCA V Semester · DAT501 · Chanakya University

TPMS is a local academic booking application. React 18 and Vite render the client, Django 5 and Django REST Framework serve the API, and PostgreSQL 16 is the required stack for the capstone demonstration. SQLite remains available for local screening when POSTGRES_DB is unset.

## Start on Windows

1. Install Python 3.11 or 3.12 and Node.js 20 or 22 LTS.
2. Extract the entire ZIP into a new folder. Close any old TPMS server windows.
3. Open the folder containing `manage.py` and double-click `START_NORTHBOUND.bat`. The first run installs dependencies, applies migrations, and fills the database with demo journeys. Keep both server windows open.
4. The React website opens at http://127.0.0.1:5173/. Django also serves a photo-led homepage at http://127.0.0.1:8000/. Use the React website for the full customer and department workflows.
5. To manage content, double-click `CREATE_ADMIN.bat` to create your own admin login, then sign in to http://127.0.0.1:8000/admin/.

The quick start uses SQLite. If your DAT501 demonstration requires PostgreSQL, start Docker Desktop, open PowerShell in the extracted project folder, copy the example configuration, and start the database **before** running the launcher for the first time.

```powershell
Copy-Item .env.example .env
docker compose up -d --wait
```

Use the same database for the website and admin. When upgrading an existing installation, back up and reuse its database and media. Copy the old `db.sqlite3` into the new folder for SQLite, or reuse the existing PostgreSQL connection via your `.env`. Apply migrations with the launcher.

## Add a destination and its photo

1. In Django Admin, open **Packages → Places → Add Place**.
2. Enter the place name and country. Upload a JPG, PNG or WebP up to 8 MB, or paste a direct image URL.
3. Leave both photo fields empty to use a bundled photo when available or try an automatic lookup by city and country via Wikipedia. A bundled default appears when there is no match or the image fails to load. To retry an unsuccessful lookup, open the place and save it again.
4. Go to **Packages → Tour packages → Add tour package**. Select the new place, set the itinerary duration, price and slots, and leave **Active** selected. Select **Featured** to prioritize the package on the home page. Refresh the site to see the new listing.

For Django used outside the development server, serve public uploaded place photos from `MEDIA_ROOT`. Visa documents use their existing private storage and access controls.

## Photo credits

- Lago di Braies hero and fallback by [Stefano Casarini on Unsplash](https://unsplash.com/photos/a-lake-surrounded-by-mountains-and-pine-trees-9oaAOwjAM48).
- Coorg landscape from the [Unsplash Coorg collection](https://unsplash.com/s/photos/coorg), [original image](https://images.unsplash.com/photo-1529057299613-a565b7ce93aa).
- Destination photos carried forward from the demo's Unsplash sources [Jaipur](https://images.unsplash.com/photo-1599661046827-dacff0c0f09a), [Bali](https://images.unsplash.com/photo-1537996194471-e657df975ab4), [Manali](https://images.unsplash.com/photo-1626621341517-bbf3d9990a23), [Goa](https://images.unsplash.com/photo-1512343879784-a960bf40e7f2), and [Udaipur](https://images.unsplash.com/photo-1615836245337-f5b9b2303f10).
- Photos found through Wikipedia link to the source on the journey detail page.

## Demonstration

1. Register on the React site and accept the terms. Search a package, open it, reserve at least one place, and view the pending request under My bookings.
2. Open the package operations ledger as an authorized user. Confirm the booking and show the status change in the customer session.
3. Repeat with a flight seat and hotel room. Submit a synthetic visa application and attach a dummy PDF. Access is restricted to the owner and authorized visa operations staff or the superuser.
4. Submit a privacy request while signed in. The operator can review and respond in Django Admin under Privacy requests. Configure the real institutional contact in TPMS_PRIVACY_CONTACT before sharing.
5. Use the React operations ledger for status changes. It records visa status history and restores package/flight capacity on cancellations. Direct Django admin edits are intended for data administration and bypass those workflow rules.

The project implements reservation requests and visa support tracking. A Payment record can be stored in the admin, but no payment gateway, ticket or invoice issuance, email service, or AI travel assistant is integrated. Privacy requests use manual operator review. The demo does not claim DPDP or GDPR compliance. Terms are a draft for the academic demonstration. Institution-approved terms, contact details, and data retention practices are needed for deployment.

For a production deployment, serve the compiled frontend and API behind one HTTPS origin, configure secrets and host settings, use a private backed-up file store and a production WSGI server, and keep DEBUG disabled. React dev and preview servers are for local development and testing.

## Project report

The report folder contains the Word and PDF versions, along with the database dictionary and generated PostgreSQL DDL. The certificate and declaration signature lines are left open for the appropriate signers. Add the university-approved emblem before formal submission if your department supplies one.
