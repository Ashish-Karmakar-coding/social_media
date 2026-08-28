# SocialApp — Minimal Social Media App

A clean, minimal social media web app with Feed, Search, and Profile pages.

**Stack**: FastAPI · MongoDB (Motor) · Cloudinary · Next.js 14 · Tailwind CSS · JWT Auth

---

## Project Structure

```
demo project(social media)/
├── backend/        ← FastAPI Python backend
└── frontend/       ← Next.js frontend
```

---

## Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.11+ |
| Node.js | 18+ |
| npm | 9+ |

You'll also need accounts/credentials for:
- **MongoDB Atlas** (free tier) — [mongodb.com/cloud/atlas](https://cloud.mongodb.com)
- **Cloudinary** (free tier) — [cloudinary.com](https://cloudinary.com)

---

## 1. Backend Setup

### Step 1 — Create and activate a virtual environment

```powershell
cd "demo project(social media)/backend"
python -m venv .venv
.venv\Scripts\activate
```

### Step 2 — Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 3 — Create your `.env` file

Copy the example and fill in your credentials:

```powershell
copy .env.example .env
```

Edit `.env`:

```env
MONGO_URI=mongodb+srv://<user>:<password>@cluster.mongodb.net
MONGO_DB_NAME=socialmedia
JWT_SECRET=pick-a-long-random-secret-string
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret
FRONTEND_URL=http://localhost:3000
```

> **Where to find Cloudinary credentials**: Log in → Dashboard → top-left shows Cloud Name, API Key, API Secret.

### Step 4 — Run the backend

```powershell
uvicorn app.main:app --reload
```

Backend runs at **http://localhost:8000**  
Interactive API docs: **http://localhost:8000/docs**

---

## 2. Frontend Setup

### Step 1 — Install dependencies (already done if npm install ran)

```powershell
cd "demo project(social media)/frontend"
npm install
```

### Step 2 — Create your `.env.local` file

```powershell
copy .env.local.example .env.local
```

`.env.local` content:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Step 3 — Run the frontend

```powershell
npm run dev
```

Frontend runs at **http://localhost:3000**

---

## Running Both Together

Open two terminals:

**Terminal 1 — Backend:**
```powershell
cd "demo project(social media)/backend"
.venv\Scripts\activate
uvicorn app.main:app --reload
```

**Terminal 2 — Frontend:**
```powershell
cd "demo project(social media)/frontend"
npm run dev
```

Then open **http://localhost:3000** in your browser.

---

## Features

### Auth
- Sign up with email + username + password
- Log in with email (or username) + password
- JWT-based authentication (stored in localStorage)

### Feed
- Reverse-chronological posts from yourself + friends
- Create text posts or image posts (uploaded to Cloudinary)
- Delete your own posts
- Infinite scroll pagination

### Profile
- View any user's profile: avatar, bio, post count, friend count
- See their posts and friend list
- Follow / unfollow from profile page
- Edit your own bio and display name

### Search
- Search users by username or display name (partial, case-insensitive)
- Follow users directly from search results

### Friends
- Mutual follow model: if A follows B and B follows A → they're friends
- Friend list visible on each profile

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/auth/signup` | Register new user |
| `POST` | `/auth/login` | Login, returns JWT |
| `GET` | `/auth/me` | Current user info |
| `GET` | `/users/{username}` | Public profile |
| `GET` | `/users/{username}/posts` | User's posts |
| `GET` | `/users/{username}/friends` | User's friend list |
| `PATCH` | `/users/me` | Update profile |
| `POST` | `/friends/{username}/follow` | Follow a user |
| `DELETE` | `/friends/{username}/follow` | Unfollow |
| `GET` | `/friends/me` | Your friend list |
| `POST` | `/posts` | Create post |
| `POST` | `/posts/upload-image` | Upload image to Cloudinary |
| `DELETE` | `/posts/{post_id}` | Delete own post |
| `GET` | `/feed` | Paginated feed |
| `GET` | `/search/users?q=` | Search users |
| `GET` | `/health` | Health check |

---

## Environment Variables Reference

### Backend (`.env`)

| Variable | Description |
|----------|-------------|
| `MONGO_URI` | MongoDB connection string |
| `MONGO_DB_NAME` | Database name (default: `socialmedia`) |
| `JWT_SECRET` | Secret key for signing JWTs |
| `JWT_ALGORITHM` | Algorithm (default: `HS256`) |
| `JWT_EXPIRE_MINUTES` | Token lifetime (default: `60`) |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary cloud name |
| `CLOUDINARY_API_KEY` | Cloudinary API key |
| `CLOUDINARY_API_SECRET` | Cloudinary API secret |
| `FRONTEND_URL` | Allowed CORS origin |

### Frontend (`.env.local`)

| Variable | Description |
|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Backend URL (default: `http://localhost:8000`) |
# social_media
