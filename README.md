# Atlas — AI Healthcare Receptionist & Clinic Infrastructure

Atlas is an AI-powered healthcare receptionist and clinic infrastructure platform designed to help medical and dental clinics manage patient enquiries and appointment-related requests beyond normal opening hours.

**The vision:** Healthcare doesn't stop at the clinic door. Atlas helps clinics maintain digital connections with patients while allowing healthcare teams to focus on in-person care.

## Current Capabilities

* **AI-powered request understanding:** Uses OpenAI's `gpt-4.1-mini` to classify patient requests into defined intents.
* **Healthcare request handling:** Supports greetings, clinic opening hours, contact information, doctor discovery, appointment enquiries, and booking-related requests.
* **Specialty-aware matching:** Prototype support for Dental, Dermatology, General Medicine, Orthopedics, and Gynecology.
* **Backend API:** FastAPI endpoints for interacting with the receptionist and managing prototype clinic data.
* **Authentication:** Registration and login with Argon2id password hashing.
* **Session security:** Cryptographically random session tokens, hashed token storage, session expiration, revocation checks, and authenticated user retrieval.
* **Role-based access control:** Authorization infrastructure is being developed for platform administrators, clinic owners, doctors, and receptionists.
* **Database foundation:** SQLAlchemy models for organizations, users, subscriptions, packages, features, payments, credit records, audit logs, and sessions.

## Technology Stack

* Python
* FastAPI
* SQLAlchemy
* SQLite (development)
* Pydantic
* OpenAI API
* Argon2id password hashing

## Architecture

The backend is organized into modules for API routes, AI request understanding, clinic and appointment actions, authentication, security, and database models.

Atlas is being developed toward a multi-tenant architecture in which each clinic's data must remain isolated from other organizations. Full organization-level access enforcement is still in progress.

## Running the Backend Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/hxxns-code/atlas.git
   cd atlas
   ```

2. Create and activate a Python virtual environment.

3. Install the project's dependencies using your local dependency file, once available.

4. Create a `.env` file in the project root and configure your OpenAI API key:

   ```dotenv
   OPENAI_API_KEY=your_api_key_here
   ```

5. Initialize the database:

   ```bash
   python -m end.init_db
   ```

6. Start the development server:

   ```bash
   python -m uvicorn end.main1:app --reload
   ```

7. Open the interactive API documentation at `http://127.0.0.1:8000/docs`.

## Security & Development

Security is being implemented incrementally, including password hashing, authenticated sessions, role-based authorization, organization-level isolation, protected administrative routes, and audit logging.

This repository represents an active development project. The clinic and doctor records currently used by the prototype are demonstration data, not production customer deployments.

**Important:** Never commit API keys, `.env` files, local databases, session tokens, or other credentials.

## Project Status

Atlas is under active development. The current focus is strengthening the backend security and authorization foundations before connecting the clinic management dashboard to the APIs.
