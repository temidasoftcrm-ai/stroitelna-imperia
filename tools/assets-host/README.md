# imperia-assets — моделите от нашия облак (02.12.2026)

Тежките модели (`dist-heavy/`, ~620 MB GLB, meshopt + WebP) се раздават от станцията вместо от Cloudflare R2.

| | |
|---|---|
| Услуга | TemidaRun (Coolify) → проект „СТРОИТЕЛНА ИМПЕРИЯ“ → `imperia-assets` (uuid `nvufzattft0ngndyyguo6cmq`), Caddy 2.11, 256 MB / 1 CPU, само четене |
| Данни | `~/imperia-assets/heavy` на станцията (+ `.br`/`.gz` до всеки .glb), `~/imperia-assets/Caddyfile` |
| Път | Cloudflare (кеш) → тунел → tb-router (`imperia-assets.temidasoft.com`, `imperia-assets-test.temidasoft.com`) → Traefik → Caddy |
| Адреси | **https://imperia-assets.temidasoft.com/** (за играта) и https://imperia-assets-test.temidasoft.com/ (проби); `/healthz` |
| Мрежа | ръчно създадена (`10.250.2.0/24`, адресите на Docker са изчерпани): `docker network create --attachable --subnet 10.250.2.0/24 nvufzattft0ngndyyguo6cmq` |

- Заглавки: `model/gltf-binary`, ETag/304, CORS само за домейните на играта, `?v=…` → `max-age=31536000, immutable`, без версия → 7 дни.
- Опресняване: `node _source/compress-heavy.mjs && tools/assets-host/sync.sh` (без рестарт).
- Следене: пулсът на станцията (проверка „Империя: модели“). Архив: само Caddyfile (данните са в git + R2 и се пресъздават).
- **Cloudflare кеш:** Cache Rule „imperia-assets кеш моделите“ (двете имена → Eligible for cache, TTL по cache-control). Кешът е по Origin (всеки разрешен домейн — свое копие). Мерено 02.12: студен 165 MB / ~16 s (станцията), топъл ~7 s, станцията 2 MB.
- Превключване (с новата версия, само след одобрение): `node _source/compress-heavy.mjs && tools/assets-host/sync.sh`, после `node deploy.mjs --base https://imperia-assets.temidasoft.com/`. Откат: `--base https://assets.imperia.temidasoft.com/` (R2 остава).
- `assets/nashi/` не минава оттук — deploy.mjs го слага в сайта.
- `assets/_svaleni/` (резервата за ?nashi_*=0) е тук като `/_svaleni/` — sync.sh го сгъстява в dist-heavy/_svaleni (compress-heavy `--src/--out`); config.js го пренасочва онлайн (комит 8fad4d9), deploy.mjs не го слага в сайта.
- Скрити файлове (`.*`, напр. `.wrangler`) не се качват и не се раздават (404). `/healthz` е `no-store` (никога от кеша на Cloudflare).
