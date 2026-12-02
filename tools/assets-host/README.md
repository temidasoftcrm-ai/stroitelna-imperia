# imperia-assets — моделите от нашия облак (02.12.2026)

Тежките модели (`dist-heavy/`, ~620 MB GLB, meshopt + WebP) се раздават от станцията вместо от Cloudflare R2.

| | |
|---|---|
| Услуга | TemidaRun (Coolify) → проект „СТРОИТЕЛНА ИМПЕРИЯ“ → `imperia-assets` (uuid `nvufzattft0ngndyyguo6cmq`), Caddy 2.11, 256 MB / 1 CPU, само четене |
| Данни | `~/imperia-assets/heavy` на станцията (+ `.br`/`.gz` до всеки .glb), `~/imperia-assets/Caddyfile` |
| Път | Cloudflare (кеш) → тунел → tb-router (`imperia-assets-test.temidasoft.com`) → Traefik → Caddy |
| Тестов адрес | https://imperia-assets-test.temidasoft.com/ (`/healthz`) |
| Мрежа | ръчно създадена (`10.250.2.0/24`, адресите на Docker са изчерпани): `docker network create --attachable --subnet 10.250.2.0/24 nvufzattft0ngndyyguo6cmq` |

- Заглавки: `model/gltf-binary`, ETag/304, CORS само за домейните на играта, `?v=…` → `max-age=31536000, immutable`, без версия → 7 дни.
- Опресняване: `node _source/compress-heavy.mjs && tools/assets-host/sync.sh` (без рестарт).
- Следене: пулсът на станцията (проверка „Империя: модели“). Архив: само Caddyfile (данните са в git + R2 и се пресъздават).
- **Cloudflare кеш:** `.glb` не се кешира по подразбиране → нужно е Cache Rule „Eligible for cache“ за хоста (иначе всяко сваляне минава през качването на станцията ~90 Mbit/s).
- Превключването на `assets.imperia.temidasoft.com` (config.js / deploy.mjs `--base`) — само след одобрение. R2 остава.
