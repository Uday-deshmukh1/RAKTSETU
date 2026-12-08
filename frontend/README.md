# RaktSetu Frontend

React interface for the RaktSetu blood-donation mobilisation prototype. See the [project README](../README.md) for the problem, team context and backend setup.

## Current behaviour

The application provides donor and organiser views for drives, registration, QR check-in, analytics, reminders and a simulation lab.

[src/context/AppContext.jsx](src/context/AppContext.jsx) manages mock records and browser-local persistence. It starts with a demo donor identity. The current context does not connect these actions to the FastAPI backend; role switching is a frontend preview.

## Run locally

From this directory:

```sh
npm ci
npm run dev
```

Use Node.js and npm compatible with the committed Vite version. Open the URL printed by Vite.

| Command | Purpose |
| --- | --- |
| `npm run build` | Create `dist/` |
| `npm run preview` | Preview the build |
| `npm run lint` | Run Oxlint |

## Structure

| Path | Responsibility |
| --- | --- |
| [src/App.jsx](src/App.jsx) | Application setup and routes |
| [src/pages/donor/](src/pages/donor/) | Donor journey |
| [src/pages/organizer/](src/pages/organizer/) | Organiser tools |
| [src/layouts/](src/layouts/) | Role-specific layout |
| [src/context/AppContext.jsx](src/context/AppContext.jsx) | Demo state and actions |
| [src/data/mockData.js](src/data/mockData.js) | Seed examples |
| [src/routes/ProtectedRoute.jsx](src/routes/ProtectedRoute.jsx) | Client-side navigation guard |

## Stack

React, Vite, Tailwind CSS, React Router, Recharts, Lucide icons and QR generation/scanning packages.

## Integration plan

Use [the backend route contract](../backend/routes.md) when replacing mock actions with HTTP calls. Handle authentication, validation errors, loading states and permission failures explicitly. Browser storage and route guards do not provide server-side access control.

Verify one complete donor registration and organiser check-in journey against the API before describing the application as integrated.
