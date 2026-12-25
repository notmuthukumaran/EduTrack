# EduTrack React frontend

The frontend is part of the EduTrack repository. Start Django on port 8000 and then run:

```bash
npm ci
npm run dev
```

Open http://127.0.0.1:5173/. Vite proxies API/media requests to Django by default. The example frontend environment file uses `VITE_API_BASE_URL=/api/`. For a direct API URL, configure Django's CSRF trusted origins and CORS allowed origins explicitly.

```bash
npm test
npm run lint
npm run build
```

The production build uses `/static/` as its base path and is collected by Django/WhiteNoise. The student attendance scanner lazy-loads jsQR only when opened. Browser camera and location permissions require a secure context. See the root [README](../README.md) and [deployment guide](../docs/INSTALLATION_DEPLOYMENT.md).
