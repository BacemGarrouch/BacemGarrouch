# CGI ENIT

A member space for the industrial engineering club (Club Génie Industriel) at ENIT. Demo stage. The interface is in French.

## What members can do

- Browse events, company visits and training, and register. Full activities have a waiting list.
- Follow project tasks on a shared board that updates live for everyone.
- See announcements, the calendar, the directory, resources and the points ranking.

Pole leads can create activities and mark attendance.

## How it is built

Next.js 16 and React 19, with Supabase for authentication, data and live updates.

- `proxy.ts` sends visitors without a session to the login page before any member page loads.
- Board moves and attendance changes appear at once and roll back if the database refuses them.
- Registration goes through a database function, `register_to_activity`, not a direct insert.

## Run it

```bash
npm install
npm run dev
```

Set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` in `.env.local`. The database schema and its
functions are not in this repository yet; the expected tables are described in `lib/supabase/database.types.ts`.
